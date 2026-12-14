from src.components.models.academic import Schedule
from src.components.models.academic import Session as ClassSession
from src.components.models.attendance import AttendanceRecord
from src.components.models.person import Person
from src.components.validate.academic import ScheduleOut, SessionOut
from src.components.validate.attendance import AttendanceRecordOut


def to_schedule_out(schedule: Schedule) -> ScheduleOut:
    """Serialize a Schedule ORM model into a ScheduleOut response."""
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


def to_session_out(session_obj: ClassSession, schedule: Schedule | None = None) -> SessionOut:
    """Serialize a Session ORM model into a SessionOut response."""
    sched = schedule or session_obj.schedule
    return SessionOut(
        id=session_obj.id,
        schedule_id=session_obj.schedule_id,
        session_date=session_obj.session_date,
        status=session_obj.status,
        group_name=sched.group.name if sched and sched.group else None,
        subject_name=sched.subject.name if sched and sched.subject else None,
        teacher_name=sched.teacher.full_name if sched and sched.teacher else None,
        start_time=sched.start_time if sched else None,
        end_time=sched.end_time if sched else None,
        room=sched.room if sched else None,
    )


def to_attendance_record_out(
    record: AttendanceRecord, person: Person | None = None
) -> AttendanceRecordOut:
    """Serialize an AttendanceRecord ORM model into an AttendanceRecordOut response."""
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
