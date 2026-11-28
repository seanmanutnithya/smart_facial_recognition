from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.academic import Group, Schedule, Semester, Subject
from app.models.academic import Session as ClassSession
from app.models.user import User
from app.schemas.academic import (
    ScheduleCreate,
    ScheduleOut,
    ScheduleUpdate,
    SessionCreate,
    SessionOut,
)

router = APIRouter(tags=["Schedules & Sessions"])


# ==================== Schedules ====================


@router.get("/schedules", response_model=list[ScheduleOut])
def list_schedules(
    group_id: int | None = None,
    semester_id: int | None = None,
    teacher_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    """List schedules with optional filters."""
    query = (
        select(Schedule)
        .options(
            joinedload(Schedule.group),
            joinedload(Schedule.subject),
            joinedload(Schedule.teacher),
        )
    )
    if group_id is not None:
        query = query.where(Schedule.group_id == group_id)
    if semester_id is not None:
        query = query.where(Schedule.semester_id == semester_id)
    if teacher_id is not None:
        query = query.where(Schedule.teacher_id == teacher_id)

    schedules = db.scalars(query.order_by(Schedule.weekday, Schedule.start_time)).unique().all()

    return [
        ScheduleOut(
            id=s.id,
            group_id=s.group_id,
            subject_id=s.subject_id,
            teacher_id=s.teacher_id,
            semester_id=s.semester_id,
            weekday=s.weekday,
            start_time=s.start_time,
            end_time=s.end_time,
            room=s.room,
            group_name=s.group.name if s.group else None,
            subject_name=s.subject.name if s.subject else None,
            teacher_name=s.teacher.full_name if s.teacher else None,
        )
        for s in schedules
    ]


@router.post("/schedules", response_model=ScheduleOut, status_code=status.HTTP_201_CREATED)
def create_schedule(
    body: ScheduleCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Create a new weekly schedule rule."""
    # Validate foreign keys exist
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

    # Reload with relationships
    db.refresh(schedule, attribute_names=["group", "subject", "teacher"])
    return ScheduleOut(
        id=schedule.id,
        group_id=schedule.group_id,
        subject_id=schedule.subject_id,
        teacher_id=schedule.teacher_id,
        semester_id=schedule.semester_id,
        weekday=schedule.weekday,
        start_time=schedule.start_time,
        end_time=schedule.end_time,
        room=schedule.room,
        group_name=schedule.group.name if schedule.group else None,
        subject_name=schedule.subject.name if schedule.subject else None,
        teacher_name=schedule.teacher.full_name if schedule.teacher else None,
    )


@router.put("/schedules/{schedule_id}", response_model=ScheduleOut)
def update_schedule(
    schedule_id: int,
    body: ScheduleUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Update a schedule's editable fields."""
    schedule = db.get(Schedule, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(schedule, field, value)

    db.commit()
    db.refresh(schedule, attribute_names=["group", "subject", "teacher"])
    return ScheduleOut(
        id=schedule.id,
        group_id=schedule.group_id,
        subject_id=schedule.subject_id,
        teacher_id=schedule.teacher_id,
        semester_id=schedule.semester_id,
        weekday=schedule.weekday,
        start_time=schedule.start_time,
        end_time=schedule.end_time,
        room=schedule.room,
        group_name=schedule.group.name if schedule.group else None,
        subject_name=schedule.subject.name if schedule.subject else None,
        teacher_name=schedule.teacher.full_name if schedule.teacher else None,
    )


@router.delete("/schedules/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule(
    schedule_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    schedule = db.get(Schedule, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")
    db.delete(schedule)
    db.commit()


# ==================== Sessions ====================


@router.get("/sessions", response_model=list[SessionOut])
def list_sessions(
    date_filter: date | None = Query(None, alias="date", description="Filter by date"),
    group_id: int | None = None,
    schedule_id: int | None = None,
    status_filter: str | None = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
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

    # If teacher role, only show their own sessions
    if current_user.role == "teacher":
        query = query.where(Schedule.teacher_id == current_user.id)

    sessions = db.scalars(
        query.order_by(ClassSession.session_date.desc())
    ).unique().all()

    return [
        SessionOut(
            id=s.id,
            schedule_id=s.schedule_id,
            session_date=s.session_date,
            status=s.status,
            group_name=s.schedule.group.name if s.schedule.group else None,
            subject_name=s.schedule.subject.name if s.schedule.subject else None,
            teacher_name=s.schedule.teacher.full_name if s.schedule.teacher else None,
            start_time=s.schedule.start_time,
            end_time=s.schedule.end_time,
            room=s.schedule.room,
        )
        for s in sessions
    ]


@router.post("/sessions", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
def create_session(
    body: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Create a new dated session for a schedule."""
    schedule = db.get(Schedule, body.schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")

    # Check for duplicate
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

    # Reload with relationships
    db.refresh(schedule, attribute_names=["group", "subject", "teacher"])
    return SessionOut(
        id=session_obj.id,
        schedule_id=session_obj.schedule_id,
        session_date=session_obj.session_date,
        status=session_obj.status,
        group_name=schedule.group.name if schedule.group else None,
        subject_name=schedule.subject.name if schedule.subject else None,
        teacher_name=schedule.teacher.full_name if schedule.teacher else None,
        start_time=schedule.start_time,
        end_time=schedule.end_time,
        room=schedule.room,
    )


@router.post("/sessions/{session_id}/close", response_model=SessionOut)
def close_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Close a session (we will auto-mark absent in Step 6)."""
    session_obj = db.get(ClassSession, session_id)
    if session_obj is None:
        raise HTTPException(status_code=404, detail="Session not found")
    if session_obj.status == "closed":
        raise HTTPException(status_code=400, detail="Session is already closed")

    session_obj.status = "closed"
    db.commit()
    db.refresh(session_obj)

    schedule = db.get(Schedule, session_obj.schedule_id)
    db.refresh(schedule, attribute_names=["group", "subject", "teacher"])
    return SessionOut(
        id=session_obj.id,
        schedule_id=session_obj.schedule_id,
        session_date=session_obj.session_date,
        status=session_obj.status,
        group_name=schedule.group.name if schedule.group else None,
        subject_name=schedule.subject.name if schedule.subject else None,
        teacher_name=schedule.teacher.full_name if schedule.teacher else None,
        start_time=schedule.start_time,
        end_time=schedule.end_time,
        room=schedule.room,
    )
