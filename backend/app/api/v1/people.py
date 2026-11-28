from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.person import Person
from app.models.academic import GroupMember
from app.models.user import User
from app.schemas.people import PersonCreate, PersonOut, PersonUpdate

router = APIRouter(prefix="/people", tags=["People"])


@router.get("", response_model=dict)
def list_people(
    q: str | None = Query(None, description="Search by name or code"),
    group_id: int | None = Query(None, description="Filter by group ID"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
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

    total = db.scalar(
        select(func.count()).select_from(query.subquery())
    )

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


@router.post("", response_model=PersonOut, status_code=status.HTTP_201_CREATED)
def create_person(
    body: PersonCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Person:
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


@router.get("/{person_id}", response_model=PersonOut)
def get_person(
    person_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Person:
    """Get a single person by ID."""
    person = db.get(Person, person_id)
    if person is None or person.is_deleted:
        raise HTTPException(status_code=404, detail="Person not found")
    return person


@router.put("/{person_id}", response_model=PersonOut)
def update_person(
    person_id: int,
    body: PersonUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Person:
    """Update a person's details."""
    person = db.get(Person, person_id)
    if person is None or person.is_deleted:
        raise HTTPException(status_code=404, detail="Person not found")

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(person, field, value)

    db.commit()
    db.refresh(person)
    return person


@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(
    person_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Soft-delete a person (sets is_deleted = True, does NOT remove from DB)."""
    person = db.get(Person, person_id)
    if person is None or person.is_deleted:
        raise HTTPException(status_code=404, detail="Person not found")

    person.is_deleted = True
    db.commit()
