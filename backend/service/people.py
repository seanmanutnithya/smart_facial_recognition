from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as DbSession

from ai.core.face_engine import FaceEngine
from config.settings import get_settings
from models.tables import FaceEmbedding, Group, GroupMember, Person, User
from service.audit import write_audit
from utils.errors import AppError, not_found


def person_out(p: Person, groups: list[str] | None = None) -> dict:
    return {"id": p.id, "code": p.code, "name": p.full_name, "date_of_birth": p.date_of_birth,
            "person_type": p.person_type, "groups": groups or [],
            "photo_url": f"/api/v1/people/{p.id}/photo" if p.photo_path else None}


def _groups_of(db: DbSession, person_ids: list[int]) -> dict[int, list[str]]:
    rows = db.execute(select(GroupMember.person_id, Group.name)
                      .join(Group, Group.id == GroupMember.group_id)
                      .where(GroupMember.person_id.in_(person_ids))).all()
    out: dict[int, list[str]] = {}
    for pid, name in rows:
        out.setdefault(pid, []).append(name)
    return out


def get_person(db: DbSession, person_id: int) -> Person:
    p = db.get(Person, person_id)
    if not p or p.is_deleted:
        raise not_found("Person")
    return p


def create_person(db: DbSession, user: User, data) -> dict:
    p = Person(code=data.code, full_name=data.full_name, date_of_birth=data.date_of_birth,
               person_type=data.person_type)
    db.add(p)
    try:
        db.flush()
        for gid in data.group_ids:
            if not db.get(Group, gid):
                raise not_found(f"Group {gid}")
            db.add(GroupMember(group_id=gid, person_id=p.id))
        write_audit(db, user.id, "person.create", "persons", p.id, new={"code": p.code})
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AppError(409, "CONFLICT", f"Code '{data.code}' already exists")
    return person_out(p, _groups_of(db, [p.id]).get(p.id))


def list_people(db: DbSession, group_id: int | None, q: str | None, page: int, size: int) -> dict:
    stmt = select(Person).where(Person.is_deleted.is_(False))
    if group_id:
        stmt = stmt.where(Person.id.in_(select(GroupMember.person_id).where(GroupMember.group_id == group_id)))
    if q:
        like = f"%{q}%"
        stmt = stmt.where(Person.full_name.ilike(like) | Person.code.ilike(like))
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = db.scalars(stmt.order_by(Person.full_name).limit(size).offset((page - 1) * size)).all()
    groups = _groups_of(db, [p.id for p in rows])
    return {"items": [person_out(p, groups.get(p.id)) for p in rows], "total": total,
            "page": page, "size": size}


def get_person_detail(db: DbSession, person_id: int) -> dict:
    p = get_person(db, person_id)
    out = person_out(p, _groups_of(db, [p.id]).get(p.id))
    out["face_samples"] = db.scalar(select(func.count()).select_from(FaceEmbedding)
                                    .where(FaceEmbedding.person_id == p.id))
    return out


def update_person(db: DbSession, user: User, person_id: int, data) -> dict:
    p = get_person(db, person_id)
    old = {"full_name": p.full_name, "date_of_birth": str(p.date_of_birth), "person_type": p.person_type}
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    p.updated_at = func.now()
    write_audit(db, user.id, "person.update", "persons", p.id, old=old,
                new=data.model_dump(exclude_unset=True, mode="json"))
    db.commit()
    return person_out(p, _groups_of(db, [p.id]).get(p.id))


def soft_delete_person(db: DbSession, user: User, person_id: int) -> None:
    p = get_person(db, person_id)
    p.is_deleted = True          # history is kept (BRU-1)
    p.updated_at = func.now()
    write_audit(db, user.id, "person.delete", "persons", p.id)
    db.commit()


def enroll_faces(db: DbSession, user: User, person_id: int, images: list, engine: FaceEngine) -> dict:
    """images: list of (filename, BGR array, original bytes). One embedding per good photo."""
    p = get_person(db, person_id)
    results, saved = [], 0
    for name, img, raw in images:
        faces = engine.analyze(img)
        if len(faces) != 1:
            results.append({"file": name, "accepted": False,
                            "reason": "no_face" if not faces else "multiple_faces"})
            continue
        face = faces[0]
        problem = face.quality_problem()
        if problem:
            results.append({"file": name, "accepted": False, "reason": problem})
            continue
        db.add(FaceEmbedding(person_id=p.id, embedding=face.embedding.tolist(), quality=face.det_score))
        if not p.photo_path:   # first good photo becomes the profile photo
            path = Path(get_settings().upload_dir) / "people" / f"{p.id}.jpg"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            p.photo_path = str(path)
        saved += 1
        results.append({"file": name, "accepted": True, "quality": round(face.det_score, 3)})
    write_audit(db, user.id, "person.enroll", "persons", p.id, new={"samples_added": saved})
    db.commit()
    return {"person_id": p.id, "samples_added": saved, "results": results}
