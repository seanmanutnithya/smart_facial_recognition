from datetime import date

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.orm import Session

from src.components.config.database import get_db
from src.components.controller import schedules_controller
from src.components.middleware.auth import get_current_user
from src.components.models.user import User
from src.components.validate.academic import (
    ScheduleCreate,
    ScheduleOut,
    ScheduleUpdate,
    SessionCreate,
    SessionOut,
)

router = APIRouter(tags=["Schedules & Sessions"])


@router.get("/schedules", response_model=list[ScheduleOut])
def list_schedules(
    group_id: int | None = None,
    semester_id: int | None = None,
    teacher_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ScheduleOut]:
    """List schedules with optional filters."""
    return schedules_controller.list_schedules(group_id, semester_id, teacher_id, db)


@router.post("/schedules", response_model=ScheduleOut, status_code=status.HTTP_201_CREATED)
def create_schedule(
    body: ScheduleCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ScheduleOut:
    """Create a new weekly schedule rule."""
    return schedules_controller.create_schedule(body, db)


@router.post("/schedules/import-pdf", status_code=status.HTTP_201_CREATED)
async def import_schedules_from_pdf(
    group_id: int = Form(...),
    semester_id: int = Form(...),
    file: UploadFile = File(..., description="Timetable PDF file"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Upload a timetable PDF to extract and populate class schedules automatically."""
    return await schedules_controller.import_schedules_from_pdf(
        group_id, semester_id, file, db
    )


@router.put("/schedules/{schedule_id}", response_model=ScheduleOut)
def update_schedule(
    schedule_id: int,
    body: ScheduleUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ScheduleOut:
    """Update a schedule's editable fields."""
    return schedules_controller.update_schedule(schedule_id, body, db)


@router.delete("/schedules/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule(
    schedule_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    schedules_controller.delete_schedule(schedule_id, db)


@router.get("/sessions", response_model=list[SessionOut])
def list_sessions(
    date_filter: date | None = Query(None, alias="date", description="Filter by date"),
    group_id: int | None = None,
    schedule_id: int | None = None,
    status_filter: str | None = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SessionOut]:
    """List sessions with optional filters."""
    return schedules_controller.list_sessions(
        date_filter, group_id, schedule_id, status_filter, current_user, db
    )


@router.post("/sessions", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
def create_session(
    body: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SessionOut:
    """Create a new dated session for a schedule."""
    return schedules_controller.create_session(body, db)
