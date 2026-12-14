from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from src.components.config.database import get_db
from src.components.controller import attendance_controller
from src.components.middleware.auth import get_current_user
from src.components.models.user import User
from src.components.validate.attendance import (
    AttendanceManualUpdate,
    AttendanceRecordOut,
    FaceEnrollResponse,
    ReportOut,
    ScanResponse,
)

router = APIRouter(tags=["Attendance & Faces"])


@router.post(
    "/people/{person_id}/faces",
    response_model=FaceEnrollResponse,
    status_code=status.HTTP_201_CREATED,
)
async def enroll_faces(
    person_id: int,
    images: list[UploadFile] = File(..., description="3–5 face photos"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FaceEnrollResponse:
    """Upload photos to enrol a person's face embeddings."""
    return await attendance_controller.enroll_faces(person_id, images, db)


@router.post("/attendance/scan", response_model=ScanResponse)
async def scan_face(
    session_id: int = Form(...),
    image: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ScanResponse:
    """Process a live camera frame and apply attendance rules."""
    return await attendance_controller.scan_face(session_id, image, db)


@router.get("/sessions/{session_id}/attendance", response_model=list[AttendanceRecordOut])
def get_session_attendance(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AttendanceRecordOut]:
    """List all attendance records for a session."""
    return attendance_controller.get_session_attendance(session_id, db)


@router.patch("/attendance/{record_id}", response_model=AttendanceRecordOut)
def manual_update_attendance(
    record_id: int,
    body: AttendanceManualUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AttendanceRecordOut:
    """Manually change an attendance status and write an audit log entry."""
    return attendance_controller.manual_update_attendance(
        record_id, body, current_user, db
    )


@router.post("/sessions/{session_id}/close")
def close_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Close a session and auto-mark missing group members as absent."""
    return attendance_controller.close_session(session_id, db)


@router.get("/audit-logs", response_model=list[dict])
def list_audit_logs(
    entity_id: int | None = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    """Return recent audit log entries (admin only)."""
    return attendance_controller.list_audit_logs(entity_id, limit, current_user, db)


@router.get("/reports/summary", response_model=ReportOut)
def attendance_report(
    group_id: int,
    semester_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReportOut:
    """Compute per-person attendance summary for a group in a semester."""
    return attendance_controller.attendance_report(group_id, semester_id, db)
