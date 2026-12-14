from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.components.models.academic import GroupMember
from src.components.models.person import Person
from src.components.validate.people import PersonCreate, PersonOut, PersonUpdate


def _get_active_person(person_id: int, db: Session) -> Person:
    """Fetch a non-deleted person or raise 404."""
    person = db.get(Person, person_id)
    if person is None or person.is_deleted:
        raise HTTPException(status_code=404, detail="Person not found")
    return person


def list_people(
    q: str | None,
    group_id: int | None,
    page: int,
    page_size: int,
    db: Session,
) -> dict:
    """List people with optional search and group filter, with pagination."""
    query = select(Person).where(Person.is_deleted == False)  # noqa: E712

    if q:
        pattern = f"%{q}%"
        query = query.where(Person.full_name.ilike(pattern) | Person.code.ilike(pattern))

    if group_id is not None:
        query = query.join(GroupMember, GroupMember.person_id == Person.id).where(
            GroupMember.group_id == group_id
        )

    total = db.scalar(select(func.count()).select_from(query.subquery()))
    people = db.scalars(
        query.order_by(Person.full_name)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return {
        "items": [PersonOut.model_validate(p) for p in people],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


def create_person(body: PersonCreate, db: Session) -> Person:
    """Create a new person (student or employee)."""
    existing = db.scalar(select(Person).where(Person.code == body.code))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Person with code '{body.code}' already exists",
        )

    person = Person(**body.model_dump())
    db.add(person)
    db.commit()
    db.refresh(person)
    return person


def get_person(person_id: int, db: Session) -> Person:
    """Get a single active person by ID."""
    return _get_active_person(person_id, db)


def update_person(person_id: int, body: PersonUpdate, db: Session) -> Person:
    """Update a person's details."""
    person = _get_active_person(person_id, db)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(person, field, value)

    db.commit()
    db.refresh(person)
    return person


def delete_person(person_id: int, db: Session) -> None:
    """Soft-delete a person (sets is_deleted = True, does NOT remove from DB)."""
    person = _get_active_person(person_id, db)
    person.is_deleted = True
    db.commit()
