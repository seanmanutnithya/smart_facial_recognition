from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.components.models.academic import Group, GroupMember, Schedule
from src.components.models.person import Person
from src.components.validate.people import GroupCreate, GroupMemberAdd, GroupUpdate


def _get_group_or_404(group_id: int, db: Session) -> Group:
    """Fetch a group by ID or raise 404."""
    group = db.get(Group, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")
    return group


def list_groups(db: Session) -> list[Group]:
    """List all groups."""
    return list(db.scalars(select(Group).order_by(Group.name)).all())


def create_group(body: GroupCreate, db: Session) -> Group:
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


def get_group(group_id: int, db: Session) -> Group:
    """Get a single group by ID."""
    return _get_group_or_404(group_id, db)


def update_group(group_id: int, body: GroupUpdate, db: Session) -> Group:
    """Update a group's details."""
    group = _get_group_or_404(group_id, db)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(group, field, value)

    db.commit()
    db.refresh(group)
    return group


def delete_group(group_id: int, db: Session) -> None:
    """Delete a group and its memberships (CASCADE), provided it has no linked schedules."""
    group = _get_group_or_404(group_id, db)
    has_schedules = (
        db.scalar(select(func.count()).where(Schedule.group_id == group_id)) > 0
    )
    if has_schedules:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete group assigned to existing schedules",
        )
    db.delete(group)
    db.commit()


def list_group_members(group_id: int, db: Session) -> list[dict]:
    """List all active people in a group."""
    _get_group_or_404(group_id, db)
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


def add_group_members(group_id: int, body: GroupMemberAdd, db: Session) -> dict:
    """Add one or more active people to a group."""
    _get_group_or_404(group_id, db)
    added = 0
    for pid in body.person_ids:
        person = db.get(Person, pid)
        if person is None or person.is_deleted:
            continue
        if db.get(GroupMember, (group_id, pid)) is None:
            db.add(GroupMember(group_id=group_id, person_id=pid))
            added += 1

    db.commit()
    return {"added": added}


def remove_group_member(group_id: int, person_id: int, db: Session) -> None:
    """Remove a person from a group."""
    link = db.get(GroupMember, (group_id, person_id))
    if link is None:
        raise HTTPException(status_code=404, detail="Member not found in group")
    db.delete(link)
    db.commit()
