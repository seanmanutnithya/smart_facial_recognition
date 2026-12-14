from datetime import date

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from src.components.models.academic import Group, Schedule, Semester, Subject
from src.components.models.academic import Session as ClassSession
from src.components.models.user import User
from src.components.utils.serializers import to_schedule_out, to_session_out
from src.components.validate.academic import (
    ScheduleCreate,
    ScheduleOut,
    ScheduleUpdate,
    SessionCreate,
    SessionOut,
)


def list_schedules(
    group_id: int | None,
    semester_id: int | None,
    teacher_id: int | None,
    db: Session,
) -> list[ScheduleOut]:
    """List schedules with optional filters."""
    query = select(Schedule).options(
        joinedload(Schedule.group),
        joinedload(Schedule.subject),
        joinedload(Schedule.teacher),
    )
    if group_id is not None:
        query = query.where(Schedule.group_id == group_id)
    if semester_id is not None:
        query = query.where(Schedule.semester_id == semester_id)
    if teacher_id is not None:
        query = query.where(Schedule.teacher_id == teacher_id)

    schedules = db.scalars(query.order_by(Schedule.weekday, Schedule.start_time)).unique().all()
    return [to_schedule_out(s) for s in schedules]


def create_schedule(body: ScheduleCreate, db: Session) -> ScheduleOut:
    """Create a new weekly schedule rule."""
    if db.get(Group, body.group_id) is None:
        raise HTTPException(status_code=404, detail="Group not found")
    if db.get(Subject, body.subject_id) is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    if db.get(Semester, body.semester_id) is None:
        raise HTTPException(status_code=404, detail="Semester not found")
    if body.teacher_id and db.get(User, body.teacher_id) is None:
        raise HTTPException(status_code=404, detail="Teacher not found")

    schedule = Schedule(**body.model_dump())
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    db.refresh(schedule, attribute_names=["group", "subject", "teacher"])
    return to_schedule_out(schedule)


def update_schedule(schedule_id: int, body: ScheduleUpdate, db: Session) -> ScheduleOut:
    """Update a schedule's editable fields."""
    schedule = db.get(Schedule, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(schedule, field, value)

    db.commit()
    db.refresh(schedule, attribute_names=["group", "subject", "teacher"])
    return to_schedule_out(schedule)


def delete_schedule(schedule_id: int, db: Session) -> None:
    schedule = db.get(Schedule, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")
    db.delete(schedule)
    db.commit()


def list_sessions(
    date_filter: date | None,
    group_id: int | None,
    schedule_id: int | None,
    status_filter: str | None,
    current_user: User,
    db: Session,
) -> list[SessionOut]:
    """List sessions with optional filters (by date, group, schedule, status)."""
    query = (
        select(ClassSession)
        .join(Schedule, ClassSession.schedule_id == Schedule.id)
        .options(
            joinedload(ClassSession.schedule).joinedload(Schedule.group),
            joinedload(ClassSession.schedule).joinedload(Schedule.subject),
            joinedload(ClassSession.schedule).joinedload(Schedule.teacher),
        )
    )

    if date_filter is not None:
        query = query.where(ClassSession.session_date == date_filter)
    if group_id is not None:
        query = query.where(Schedule.group_id == group_id)
    if schedule_id is not None:
        query = query.where(ClassSession.schedule_id == schedule_id)
    if status_filter is not None:
        query = query.where(ClassSession.status == status_filter)

    if current_user.role == "teacher":
        query = query.where(Schedule.teacher_id == current_user.id)

    sessions = db.scalars(query.order_by(ClassSession.session_date.desc())).unique().all()
    return [to_session_out(s) for s in sessions]


def create_session(body: SessionCreate, db: Session) -> SessionOut:
    """Create a new dated session for a schedule."""
    schedule = db.get(Schedule, body.schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")

    existing = db.scalar(
        select(ClassSession).where(
            ClassSession.schedule_id == body.schedule_id,
            ClassSession.session_date == body.session_date,
        )
    )
    if existing:
        raise HTTPException(status_code=409, detail="Session already exists for this date")

    session_obj = ClassSession(
        schedule_id=body.schedule_id,
        session_date=body.session_date,
        status="open",
    )
    db.add(session_obj)
    db.commit()
    db.refresh(session_obj)
    db.refresh(schedule, attribute_names=["group", "subject", "teacher"])
    return to_session_out(session_obj, schedule)
