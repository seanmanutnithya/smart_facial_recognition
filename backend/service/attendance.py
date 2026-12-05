from datetime import date, datetime, timezone

import numpy as np
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session as DbSession

from ai.core.face_engine import FaceEngine
from ai.core.matching import decide
from config.settings import get_settings
from constant import attendance as C
from models.tables import (AttendanceRecord, ClassSession, FaceEmbedding, GroupMember, Person,
                           Schedule, User)
from service.audit import write_audit
from service.rules import window_status
from utils.errors import not_found, forbidden


# ---------- sessions ----------
def _check_access(user: User, session: ClassSession) -> None:
    if user.role != C.ROLE_ADMIN and session.schedule.teacher_id != user.id:
        raise forbidden("This session belongs to another teacher")


def get_session(db: DbSession, user: User, session_id: int) -> ClassSession:
    s = db.get(ClassSession, session_id)
    if not s:
        raise not_found("Session")
    _check_access(user, s)
    return s


def session_out(s: ClassSession) -> dict:
    sc = s.schedule
    return {"id": s.id, "date": s.session_date, "status": s.status, "group": sc.group.name,
            "subject": sc.subject.name, "start_time": sc.start_time, "end_time": sc.end_time,
            "room": sc.room}


def list_sessions(db: DbSession, user: User, day: date | None, group_id: int | None) -> list[dict]:
    day = day or datetime.now(get_settings().tz).date()
    # Create the day's sessions from the weekly schedules if they don't exist yet
    from models.tables import Semester
    due = db.scalars(
        select(Schedule.id)
        .join(Semester, Semester.id == Schedule.semester_id)
        .where(Schedule.weekday == day.isoweekday(), Semester.start_date <= day, Semester.end_date >= day)
    ).all()
    if due:
        db.execute(pg_insert(ClassSession).values(
            [{"schedule_id": sid, "session_date": day} for sid in due]
        ).on_conflict_do_nothing(index_elements=["schedule_id", "session_date"]))
        db.commit()
    stmt = select(ClassSession).join(Schedule).where(ClassSession.session_date == day)
    if user.role != C.ROLE_ADMIN:
        stmt = stmt.where(Schedule.teacher_id == user.id)
    if group_id:
        stmt = stmt.where(Schedule.group_id == group_id)
    rows = db.scalars(stmt.order_by(Schedule.start_time)).unique().all()
    return [session_out(s) for s in rows]


def close_session(db: DbSession, user: User, session_id: int) -> dict:
    s = get_session(db, user, session_id)
    if s.status == "closed":
        return {"session_id": s.id, "status": "closed", "marked_absent": 0}
    missing = db.scalars(
        select(GroupMember.person_id)
        .join(Person, Person.id == GroupMember.person_id)
        .where(GroupMember.group_id == s.schedule.group_id, Person.is_deleted.is_(False),
               ~GroupMember.person_id.in_(select(AttendanceRecord.person_id)
                                          .where(AttendanceRecord.session_id == s.id)))
    ).all()
    if missing:
        db.execute(pg_insert(AttendanceRecord).values(
            [{"session_id": s.id, "person_id": pid, "status": "absent", "method": "auto"} for pid in missing]
        ).on_conflict_do_nothing(index_elements=["session_id", "person_id"]))
    s.status = "closed"
    write_audit(db, user.id, "session.close", "sessions", s.id, new={"marked_absent": len(missing)})
    db.commit()
    return {"session_id": s.id, "status": "closed", "marked_absent": len(missing)}


# ---------- attendance list / manual edit ----------
def list_attendance(db: DbSession, user: User, session_id: int) -> dict:
    s = get_session(db, user, session_id)
    rows = db.execute(
        select(Person, AttendanceRecord)
        .join(GroupMember, GroupMember.person_id == Person.id)
        .outerjoin(AttendanceRecord, (AttendanceRecord.person_id == Person.id)
                   & (AttendanceRecord.session_id == s.id))
        .where(GroupMember.group_id == s.schedule.group_id, Person.is_deleted.is_(False))
        .order_by(Person.full_name)
    ).all()
    items, counts = [], {"present": 0, "late": 0, "absent": 0, "excused": 0, "not_arrived": 0}
    for p, a in rows:
        status = a.status if a else "not_arrived"
        counts[status] += 1
        items.append({"person_id": p.id, "code": p.code, "name": p.full_name,
                      "record_id": a.id if a else None, "status": status,
                      "checked_in_at": a.checked_in_at if a else None,
                      "method": a.method if a else None, "confidence": a.confidence if a else None})
    return {"session": session_out(s), "total": len(items), "counts": counts, "items": items}


def patch_attendance(db: DbSession, user: User, record_id: int, status: str) -> dict:
    rec = db.get(AttendanceRecord, record_id)
    if not rec:
        raise not_found("Attendance record")
    get_session(db, user, rec.session_id)  # permission check
    old = {"status": rec.status, "method": rec.method}
    rec.status, rec.method, rec.changed_by, rec.updated_at = status, "manual", user.id, func.now()
    write_audit(db, user.id, "attendance.update", "attendance_records", rec.id, old=old,
                new={"status": status, "method": "manual"})
    db.commit()
    return {"id": rec.id, "status": status, "method": "manual"}


def manual_attendance(db: DbSession, user: User, session_id: int, person_id: int, status: str) -> dict:
    """Create/overwrite a record by hand (e.g. for someone with no record yet)."""
    s = get_session(db, user, session_id)
    if not db.get(GroupMember, (s.schedule.group_id, person_id)):
        raise forbidden("Person is not in this session's group")
    existing = db.scalar(select(AttendanceRecord).where(AttendanceRecord.session_id == s.id,
                                                        AttendanceRecord.person_id == person_id))
    if existing:
        return patch_attendance(db, user, existing.id, status)
    rec = AttendanceRecord(session_id=s.id, person_id=person_id, status=status, method="manual",
                           changed_by=user.id,
                           checked_in_at=datetime.now(timezone.utc) if status in ("present", "late") else None)
    db.add(rec)
    db.flush()
    write_audit(db, user.id, "attendance.create", "attendance_records", rec.id,
                new={"status": status, "method": "manual"})
    db.commit()
    return {"id": rec.id, "status": status, "method": "manual"}


# ---------- scan ----------
def _nearest(db: DbSession, emb: np.ndarray, k: int = 10) -> list[tuple[int, float]]:
    dist = FaceEmbedding.embedding.cosine_distance(emb.tolist())
    rows = db.execute(
        select(FaceEmbedding.person_id, (1 - dist).label("sim"))
        .join(Person, Person.id == FaceEmbedding.person_id)
        .where(Person.is_deleted.is_(False)).order_by(dist).limit(k)
    ).all()
    return [(pid, float(sim)) for pid, sim in rows]


def scan(db: DbSession, user: User, session_id: int, img: np.ndarray, engine: FaceEngine) -> dict:
    cfg = get_settings()
    s = get_session(db, user, session_id)
    if s.status == "closed":
        return {"result": C.R_SESSION_CLOSED}

    faces = engine.analyze(img)
    if not faces:
        return {"result": C.R_NO_FACE}
    face = max(faces, key=lambda f: f.size)       # biggest face = closest person
    problem = face.quality_problem()
    if problem:
        return {"result": C.R_LOW_QUALITY, "reason": problem}

    person_id, sim, _ = decide(_nearest(db, face.embedding), cfg.match_threshold, cfg.match_margin)
    if person_id is None:
        return {"result": C.R_UNKNOWN, "confidence": round(sim, 3)}

    person = db.get(Person, person_id)
    info = {"id": person.id, "code": person.code, "name": person.full_name,
            "group": s.schedule.group.name,
            "photo_url": f"/api/v1/people/{person.id}/photo" if person.photo_path else None}
    if not db.get(GroupMember, (s.schedule.group_id, person_id)):
        return {"result": C.R_NOT_IN_GROUP, "person": info, "confidence": round(sim, 3)}

    now = datetime.now(cfg.tz)
    sc = s.schedule
    state = window_status(now, s.session_date, sc.start_time, sc.end_time,
                          cfg.early_minutes, cfg.grace_minutes, cfg.tz)
    if state == "too_early":
        return {"result": C.R_TOO_EARLY, "person": info}
    if state == "closed":
        return {"result": C.R_SESSION_CLOSED, "person": info}

    # Atomic insert: UNIQUE(session_id, person_id) guarantees one record even for concurrent scans
    new_id = db.scalar(pg_insert(AttendanceRecord).values(
        session_id=s.id, person_id=person_id, status=state, checked_in_at=now,
        method="face", confidence=sim
    ).on_conflict_do_nothing(index_elements=["session_id", "person_id"]).returning(AttendanceRecord.id))
    db.commit()
    if new_id is None:
        rec = db.scalar(select(AttendanceRecord).where(AttendanceRecord.session_id == s.id,
                                                       AttendanceRecord.person_id == person_id))
        return {"result": C.R_ALREADY, "person": info,
                "attendance": {"status": rec.status, "checked_in_at": rec.checked_in_at,
                               "already_recorded": True},
                "confidence": round(sim, 3)}
    return {"result": C.R_RECOGNIZED, "person": info,
            "attendance": {"status": state, "checked_in_at": now, "already_recorded": False},
            "confidence": round(sim, 3)}
