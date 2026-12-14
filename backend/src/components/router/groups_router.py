from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.components.config.database import get_db
from src.components.controller import groups_controller
from src.components.middleware.auth import get_current_user
from src.components.models.academic import Group
from src.components.models.user import User
from src.components.validate.people import (
    GroupCreate,
    GroupMemberAdd,
    GroupMemberOut,
    GroupOut,
    GroupUpdate,
)

router = APIRouter(prefix="/groups", tags=["Groups"])


@router.get("", response_model=list[GroupOut])
def list_groups(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Group]:
    """List all groups."""
    return groups_controller.list_groups(db)


@router.post("", response_model=GroupOut, status_code=status.HTTP_201_CREATED)
def create_group(
    body: GroupCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Group:
    """Create a new group (class or department)."""
    return groups_controller.create_group(body, db)


@router.get("/{group_id}", response_model=GroupOut)
def get_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Group:
    """Get a single group by ID."""
    return groups_controller.get_group(group_id, db)


@router.put("/{group_id}", response_model=GroupOut)
def update_group(
    group_id: int,
    body: GroupUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Group:
    """Update a group's details."""
    return groups_controller.update_group(group_id, body, db)


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Delete a group and its memberships (CASCADE)."""
    groups_controller.delete_group(group_id, db)


@router.get("/{group_id}/members", response_model=list[GroupMemberOut])
def list_group_members(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    """List all people in a group."""
    return groups_controller.list_group_members(group_id, db)


@router.post("/{group_id}/members", status_code=status.HTTP_201_CREATED)
def add_group_members(
    group_id: int,
    body: GroupMemberAdd,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Add one or more people to a group."""
    return groups_controller.add_group_members(group_id, body, db)


@router.delete("/{group_id}/members/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_group_member(
    group_id: int,
    person_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Remove a person from a group."""
    groups_controller.remove_group_member(group_id, person_id, db)
