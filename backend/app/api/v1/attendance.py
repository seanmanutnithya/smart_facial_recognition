import asyncio
from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.face_recognizer import FaceRecognizer
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.academic import GroupMember, Schedule
from app.models.academic import Session as ClassSession
from app.models.attendance import AttendanceRecord, AuditLog
from app.models.person import FaceEmbedding, Person
from app.models.user import User
from app.schemas.attendance import (
    AttendanceManualUpdate,
    AttendanceRecordOut,
    FaceEnrollResponse,
    ReportOut,
    ReportPersonOut,
    ScanResponse,
)
from app.services.attendance_service import AttendanceService

router = APIRouter(tags=["Attendance & Faces"])

# Thread pool for running AI inference without blocking async requests
_executor = ThreadPoolExecutor(max_workers=2)


# ==========================================================================
# Face Enrollment  — POST /people/{person_id}/faces
# ==========================================================================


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
    """
    Upload 3–5 photos to enrol a person's face embeddings.
    Each image is passed to the AI module; embeddings with sufficient
    quality are saved; low-quality / no-face images are skipped.
    """
    person = db.get(Person, person_id)
    if person is None or person.is_deleted:
        raise HTTPException(status_code=404, detail="Person not found")

    recognizer = FaceRecognizer.get_instance()
    enrolled = 0
    skipped = 0

    for upload in images:
        image_bytes = await upload.read()

        # Run AI in thread so we don't block the event loop
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            _executor, recognizer.extract_embedding, image_bytes
        )

        if not result.has_face or result.embedding is None:
            skipped += 1
            continue

        db.add(
            FaceEmbedding(
                person_id=person_id,
                embedding=result.embedding,
                quality=result.quality_score,
            )
        )
        enrolled += 1

    if enrolled > 0:
        db.commit()

    return FaceEnrollResponse(enrolled=enrolled, skipped=skipped)


# ==========================================================================
# Live Scan  — POST /attendance/scan
# ==========================================================================


@router.post("/attendance/scan", response_model=ScanResponse)
async def scan_face(
    session_id: int = Form(...),
    image: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ScanResponse:
    """
    Process a live camera frame:
    1. Run face detection + embedding (AI module, Nithya's code).
    2. Search the database for the nearest matching person.
    3. Apply attendance rules → return result to Flutter app.
    """
    image_bytes = await image.read()

    recognizer = FaceRecognizer.get_instance()
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        _executor, recognizer.extract_embedding, image_bytes
    )

    if not result.has_face:
        return ScanResponse(status="no_face", person=None, message="No face detected")

    if result.embedding is None:
        return ScanResponse(
            status="low_quality",
            person=None,
            message="Face detected but quality too low",
        )

    service = AttendanceService(db)
    scan_result = service.process_scan(
        session_id=session_id,
        embedding=result.embedding,
        confidence=result.quality_score,
    )
    return ScanResponse(**scan_result)


# ==========================================================================
# Attendance list for a session  — GET /sessions/{session_id}/attendance
# ==========================================================================


@router.get("/sessions/{session_id}/attendance", response_model=list[AttendanceRecordOut])
def get_session_attendance(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AttendanceRecordOut]:
    """List all attendance records for a session, including person info."""
    records = db.scalars(
        select(AttendanceRecord).where(AttendanceRecord.session_id == session_id)
    ).all()

    result = []
    for rec in records:
        person = db.get(Person, rec.person_id)
        result.append(
            AttendanceRecordOut(
                id=rec.id,
                session_id=rec.session_id,
                person_id=rec.person_id,
                status=rec.status,
                method=rec.method,
                confidence=rec.confidence,
                changed_by=rec.changed_by,
                person_name=person.full_name if person else None,
                person_code=person.code if person else None,
            )
        )
    return result


# ==========================================================================
# Manual toggle  — PATCH /attendance/{record_id}
# ==========================================================================


@router.patch("/attendance/{record_id}", response_model=AttendanceRecordOut)
def manual_update_attendance(
    record_id: int,
    body: AttendanceManualUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AttendanceRecordOut:
    """
    Manually change an attendance status (teacher / admin only).
    Writes an audit log entry with old and new values.
    """
    allowed = {"present", "late", "absent", "excused"}
    if body.status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Status must be one of: {allowed}",
        )

    service = AttendanceService(db)
    record = service.manual_update_attendance(
        record_id=record_id,
        new_status=body.status,
        changed_by_user=current_user,
    )
    if record is None:
        raise HTTPException(status_code=404, detail="Attendance record not found")

    person = db.get(Person, record.person_id)
    return AttendanceRecordOut(
        id=record.id,
        session_id=record.session_id,
        person_id=record.person_id,
        status=record.status,
        method=record.method,
        confidence=record.confidence,
        changed_by=record.changed_by,
        person_name=person.full_name if person else None,
        person_code=person.code if person else None,
    )


# ==========================================================================
# Close session + auto-absent  — POST /sessions/{session_id}/close
# (overrides the placeholder in schedules.py)
# ==========================================================================


@router.post("/sessions/{session_id}/close")
def close_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """
    Close a session:
    - Marks status = 'closed'
    - Auto-inserts 'absent' (method='auto') for every group member
      who does not have an attendance record yet.
    """
    service = AttendanceService(db)
    return service.close_session_and_mark_absent(session_id)


# ==========================================================================
# Audit log  — GET /audit-logs
# ==========================================================================


@router.get("/audit-logs", response_model=list[dict])
def list_audit_logs(
    entity_id: int | None = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    """Return recent audit log entries (admin only)."""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    query = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
    if entity_id is not None:
        query = query.where(AuditLog.entity_id == entity_id)

    logs = db.scalars(query).all()
    return [
        {
            "id": log.id,
            "user_id": log.user_id,
            "action": log.action,
            "entity": log.entity,
            "entity_id": log.entity_id,
            "old_value": log.old_value,
            "new_value": log.new_value,
            "created_at": log.created_at,
        }
        for log in logs
    ]


# ==========================================================================
# Attendance Summary Report  — GET /reports/summary
# ==========================================================================


@router.get("/reports/summary", response_model=ReportOut)
def attendance_report(
    group_id: int,
    semester_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReportOut:
    """
    Compute per-person attendance summary for a group in a semester.
    Returns present / late / absent / excused counts + attendance rate.
    """
    from sqlalchemy import func
    from app.models.academic import Group, Semester, Session as ClassSession, Schedule, GroupMember
    from app.models.person import Person

    group = db.get(Group, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")

    semester = db.get(Semester, semester_id)
    if semester is None:
        raise HTTPException(status_code=404, detail="Semester not found")

    # All closed sessions for this group in this semester
    sessions = db.scalars(
        select(ClassSession.id)
        .join(Schedule, ClassSession.schedule_id == Schedule.id)
        .where(
            Schedule.group_id == group_id,
            Schedule.semester_id == semester_id,
            ClassSession.status == "closed",
        )
    ).all()

    total_sessions = len(sessions)

    # All members of the group
    members = db.execute(
        select(Person.id, Person.code, Person.full_name)
        .join(GroupMember, GroupMember.person_id == Person.id)
        .where(GroupMember.group_id == group_id, Person.is_deleted == False)  # noqa: E712
        .order_by(Person.full_name)
    ).all()

    report_persons = []
    for person_id, person_code, person_name in members:
        # Count by status for this person across all group sessions
        counts = db.execute(
            select(
                AttendanceRecord.status,
                func.count(AttendanceRecord.id).label("cnt"),
            )
            .where(
                AttendanceRecord.person_id == person_id,
                AttendanceRecord.session_id.in_(sessions),
            )
            .group_by(AttendanceRecord.status)
        ).all()

        status_map = {row.status: row.cnt for row in counts}
        present = status_map.get("present", 0)
        late = status_map.get("late", 0)
        absent = status_map.get("absent", 0)
        excused = status_map.get("excused", 0)

        rate = round((present + late) / total_sessions * 100, 1) if total_sessions > 0 else 0.0

        report_persons.append(
            ReportPersonOut(
                person_id=person_id,
                person_code=person_code,
                person_name=person_name,
                total_sessions=total_sessions,
                present=present,
                late=late,
                absent=absent,
                excused=excused,
                attendance_rate=rate,
            )
        )

    return ReportOut(
        group_id=group_id,
        group_name=group.name,
        semester_id=semester_id,
        semester_name=semester.name,
        persons=report_persons,
    )
