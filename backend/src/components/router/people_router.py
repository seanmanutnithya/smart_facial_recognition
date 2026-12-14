from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.components.config.database import get_db
from src.components.controller import people_controller
from src.components.middleware.auth import get_current_user
from src.components.models.person import Person
from src.components.models.user import User
from src.components.validate.people import PersonCreate, PersonOut, PersonUpdate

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
    return people_controller.list_people(q, group_id, page, page_size, db)


@router.post("", response_model=PersonOut, status_code=status.HTTP_201_CREATED)
def create_person(
    body: PersonCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Person:
    """Create a new person (student or employee)."""
    return people_controller.create_person(body, db)


@router.get("/{person_id}", response_model=PersonOut)
def get_person(
    person_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Person:
    """Get a single person by ID."""
    return people_controller.get_person(person_id, db)


@router.put("/{person_id}", response_model=PersonOut)
def update_person(
    person_id: int,
    body: PersonUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Person:
    """Update a person's details."""
    return people_controller.update_person(person_id, body, db)


@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(
    person_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Soft-delete a person."""
    people_controller.delete_person(person_id, db)
