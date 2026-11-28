from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.academic import Group, GroupMember
from app.models.person import Person
from app.models.user import User
from app.schemas.people import (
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
    return db.scalars(select(Group).order_by(Group.name)).all()


@router.post("", response_model=GroupOut, status_code=status.HTTP_201_CREATED)
def create_group(
    body: GroupCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Group:
    """Create a new group (class or department)."""
    existing = db.scalar(select(Group).where(Group.name == body.name))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Group '{body.name}' already exists",
        )
    group = Group(**body.model_dump())
    db.add(group)
    db.commit()
    db.refresh(group)
    return group


@router.get("/{group_id}", response_model=GroupOut)
def get_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Group:
    """Get a single group by ID."""
    group = db.get(Group, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")
    return group


@router.put("/{group_id}", response_model=GroupOut)
def update_group(
    group_id: int,
    body: GroupUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Group:
    """Update a group's details."""
    group = db.get(Group, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(group, field, value)

    db.commit()
    db.refresh(group)
    return group


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Delete a group and its memberships (CASCADE)."""
    group = db.get(Group, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")
    db.delete(group)
    db.commit()


# --- Group Members ---


@router.get("/{group_id}/members", response_model=list[GroupMemberOut])
def list_group_members(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    """List all people in a group."""
    group = db.get(Group, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")

    rows = db.execute(
        select(Person.id, Person.full_name, Person.code)
        .join(GroupMember, GroupMember.person_id == Person.id)
        .where(GroupMember.group_id == group_id, Person.is_deleted == False)  # noqa: E712
        .order_by(Person.full_name)
    ).all()

    return [
        {"person_id": row.id, "full_name": row.full_name, "code": row.code}
        for row in rows
    ]


@router.post("/{group_id}/members", status_code=status.HTTP_201_CREATED)
def add_group_members(
    group_id: int,
    body: GroupMemberAdd,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Add one or more people to a group."""
    group = db.get(Group, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")

    added = 0
    for pid in body.person_ids:
        person = db.get(Person, pid)
        if person is None or person.is_deleted:
            continue
        existing = db.get(GroupMember, (group_id, pid))
        if existing is None:
            db.add(GroupMember(group_id=group_id, person_id=pid))
            added += 1

    db.commit()
    return {"added": added}


@router.delete("/{group_id}/members/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_group_member(
    group_id: int,
    person_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Remove a person from a group."""
    link = db.get(GroupMember, (group_id, person_id))
    if link is None:
        raise HTTPException(status_code=404, detail="Member not found in group")
    db.delete(link)
    db.commit()
