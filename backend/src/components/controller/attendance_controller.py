import asyncio
from concurrent.futures import ThreadPoolExecutor

from fastapi import HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.components.constant.constants import ALLOWED_ATTENDANCE_STATUSES
from src.components.helper.face_recognizer import FaceRecognizer
from src.components.models.academic import Group, GroupMember, Schedule, Semester
from src.components.models.academic import Session as ClassSession
from src.components.models.attendance import AttendanceRecord, AuditLog
from src.components.models.person import FaceEmbedding, Person
from src.components.models.user import User
from src.components.service.attendance_service import AttendanceService
from src.components.utils.serializers import to_attendance_record_out
from src.components.validate.attendance import (
    AttendanceManualUpdate,
    AttendanceRecordOut,
    FaceEnrollResponse,
    ReportOut,
    ReportPersonOut,
    ScanResponse,
)

# Thread pool for running AI inference without blocking async requests
_executor = ThreadPoolExecutor(max_workers=2)


async def enroll_faces(
    person_id: int, images: list[UploadFile], db: Session
) -> FaceEnrollResponse:
    """Upload photos to enrol a person's face embeddings."""
    person = db.get(Person, person_id)
    if person is None or person.is_deleted:
        raise HTTPException(status_code=404, detail="Person not found")

    recognizer = FaceRecognizer.get_instance()
    enrolled = 0
    skipped = 0
    loop = asyncio.get_running_loop()

    for upload in images:
        image_bytes = await upload.read()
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


async def scan_face(
    session_id: int, image: UploadFile, db: Session
) -> ScanResponse:
    """Process a live camera frame and apply attendance rules."""
    image_bytes = await image.read()
    recognizer = FaceRecognizer.get_instance()
    loop = asyncio.get_running_loop()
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


def get_session_attendance(session_id: int, db: Session) -> list[AttendanceRecordOut]:
    """List all attendance records for a session, including person info."""
    records = db.scalars(
        select(AttendanceRecord).where(AttendanceRecord.session_id == session_id)
    ).all()
    return [
        to_attendance_record_out(rec, db.get(Person, rec.person_id))
        for rec in records
    ]


def manual_update_attendance(
    record_id: int,
    body: AttendanceManualUpdate,
    current_user: User,
    db: Session,
) -> AttendanceRecordOut:
    """Manually change an attendance status and write an audit log entry."""
    if body.status not in ALLOWED_ATTENDANCE_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Status must be one of: {ALLOWED_ATTENDANCE_STATUSES}",
        )

    service = AttendanceService(db)
    record = service.manual_update_attendance(
        record_id=record_id,
        new_status=body.status,
        changed_by_user=current_user,
    )
    if record is None:
        raise HTTPException(status_code=404, detail="Attendance record not found")

    return to_attendance_record_out(record, db.get(Person, record.person_id))


def close_session(session_id: int, db: Session) -> dict:
    """Close a session and auto-mark missing group members as absent."""
    service = AttendanceService(db)
    return service.close_session_and_mark_absent(session_id)


def list_audit_logs(
    entity_id: int | None, limit: int, current_user: User, db: Session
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


def attendance_report(group_id: int, semester_id: int, db: Session) -> ReportOut:
    """Compute per-person attendance summary for a group in a semester."""
    group = db.get(Group, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")

    semester = db.get(Semester, semester_id)
    if semester is None:
        raise HTTPException(status_code=404, detail="Semester not found")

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

    members = db.execute(
        select(Person.id, Person.code, Person.full_name)
        .join(GroupMember, GroupMember.person_id == Person.id)
        .where(GroupMember.group_id == group_id, Person.is_deleted == False)  # noqa: E712
        .order_by(Person.full_name)
    ).all()

    report_persons = []
    for person_id, person_code, person_name in members:
        counts = (
            db.execute(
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
            if sessions
            else []
        )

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
