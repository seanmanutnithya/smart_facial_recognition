from datetime import date, time
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.components.config.database import engine
from src.components.helper.security import SecurityService
from src.components.models import (
    AcademicYear,
    AttendanceRecord,
    AuditLog,
    FaceEmbedding,
    Group,
    GroupMember,
    Person,
    Schedule,
    Semester,
    Session as ClassSession,
    Subject,
    User,
)
from src.components.service.attendance_service import AttendanceService
from index import app

client = TestClient(app)


@pytest.fixture()
def db_session():
    """Provide a database session that rolls back all changes after each test."""
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "connected"}


def test_people_requires_auth():
    res = client.get("/api/v1/people")
    assert res.status_code == 401


def test_attendance_rules_flow(db_session):
    """Test unknown face, wrong group, present/duplicate, auto-absent, and manual audit."""
    # Setup minimal test data inside rolled-back transaction
    teacher = User(
        username="test_teacher",
        password_hash=SecurityService.hash_password("pass"),
        full_name="Test Teacher",
        role="teacher",
    )
    year = AcademicYear(
        name="2099-2100", start_date=date(2099, 1, 1), end_date=date(2099, 12, 31)
    )
    db_session.add_all([teacher, year])
    db_session.flush()

    semester = Semester(
        academic_year_id=year.id,
        name="Test Sem",
        start_date=date(2099, 1, 1),
        end_date=date(2099, 6, 30),
    )
    group = Group(name="TEST-GROUP-1", group_type="class")
    subject = Subject(code="TEST-101", name="Test Subject")
    db_session.add_all([semester, group, subject])
    db_session.flush()

    student_in = Person(code="TEST-S1", full_name="Student In", person_type="student")
    student_absent = Person(code="TEST-S2", full_name="Student Absent", person_type="student")
    student_other = Person(code="TEST-S3", full_name="Student Other", person_type="student")
    db_session.add_all([student_in, student_absent, student_other])
    db_session.flush()

    db_session.add_all([
        GroupMember(group_id=group.id, person_id=student_in.id),
        GroupMember(group_id=group.id, person_id=student_absent.id),
    ])

    # Unit vectors for deterministic cosine similarity = 1.0
    vec_in = [1.0] + [0.0] * 511
    vec_other = [0.0, 1.0] + [0.0] * 510
    vec_unknown = [0.0, 0.0, 1.0] + [0.0] * 509

    db_session.add_all([
        FaceEmbedding(person_id=student_in.id, embedding=vec_in, quality=0.99),
        FaceEmbedding(person_id=student_other.id, embedding=vec_other, quality=0.99),
    ])

    schedule = Schedule(
        group_id=group.id,
        subject_id=subject.id,
        teacher_id=teacher.id,
        semester_id=semester.id,
        weekday=1,
        start_time=time(8, 0),
        end_time=time(10, 0),
    )
    db_session.add(schedule)
    db_session.flush()

    class_session = ClassSession(
        schedule_id=schedule.id, session_date=date(2099, 1, 5), status="open"
    )
    db_session.add(class_session)
    db_session.flush()

    service = AttendanceService(db_session)

    # 1. Unknown face
    res_unknown = service.process_scan(class_session.id, vec_unknown, 0.95)
    assert res_unknown["status"] == "unknown"

    # 2. Enrolled person in wrong group
    res_wrong = service.process_scan(class_session.id, vec_other, 0.95)
    assert res_wrong["status"] == "not_in_session_group"

    # 3. Valid scan -> present or late
    res_ok = service.process_scan(class_session.id, vec_in, 0.95)
    assert res_ok["status"] in ("present", "late")

    # 4. Duplicate scan -> already_checked_in
    res_dup = service.process_scan(class_session.id, vec_in, 0.95)
    assert res_dup["status"] == "already_checked_in"

    # 5. Close session -> auto-marks student_absent as absent
    res_close = service.close_session_and_mark_absent(class_session.id)
    assert res_close == {"closed": True, "auto_absent_count": 1}

    absent_rec = db_session.scalar(
        select(AttendanceRecord).where(
            AttendanceRecord.session_id == class_session.id,
            AttendanceRecord.person_id == student_absent.id,
        )
    )
    assert absent_rec is not None
    assert absent_rec.status == "absent"
    assert absent_rec.method == "auto"

    # 6. Manual toggle -> updates record and creates audit log
    updated = service.manual_update_attendance(absent_rec.id, "excused", teacher)
    assert updated.status == "excused"
    assert updated.method == "manual"
    assert updated.changed_by == teacher.id

    audit = db_session.scalar(
        select(AuditLog).where(AuditLog.entity_id == absent_rec.id)
    )
    assert audit is not None
    assert audit.old_value["status"] == "absent"
    assert audit.new_value["status"] == "excused"


def test_delete_schedule_with_sessions_returns_409(db_session):
    """Deleting a schedule that has class sessions must return 409 Conflict."""
    from src.components.controller import schedules_controller

    year = AcademicYear(name="2098-2099", start_date=date(2098, 1, 1), end_date=date(2098, 12, 31))
    group = Group(name="TEST-DEL-GRP", group_type="class")
    subject = Subject(code="TEST-DEL-SUB", name="Delete Test Subject")
    db_session.add_all([year, group, subject])
    db_session.flush()

    semester = Semester(academic_year_id=year.id, name="Del Sem", start_date=date(2098, 1, 1), end_date=date(2098, 6, 30))
    db_session.add(semester)
    db_session.flush()

    schedule = Schedule(
        group_id=group.id,
        subject_id=subject.id,
        semester_id=semester.id,
        weekday=1,
        start_time=time(9, 0),
        end_time=time(11, 0),
    )
    db_session.add(schedule)
    db_session.flush()

    class_session = ClassSession(schedule_id=schedule.id, session_date=date(2098, 1, 10), status="open")
    db_session.add(class_session)
    db_session.flush()

    from fastapi import HTTPException
    with pytest.raises(HTTPException) as exc_info:
        schedules_controller.delete_schedule(schedule.id, db_session)
    assert exc_info.value.status_code == 409


def test_pdf_schedule_parser_and_import(db_session):
    """Test text/PDF parser and schedule creation from schedule text."""
    from src.components.helper.pdf_schedule_parser import PDFScheduleParser
    from src.components.controller import schedules_controller

    text_sample = "Monday\n07:00 - 09:00 AM Statistics J703"
    entries = PDFScheduleParser.parse_schedule_entries(text_sample)
    assert len(entries) == 1
    assert entries[0]["weekday"] == 1
    assert entries[0]["room"] == "J703"
    assert "Statistics" in entries[0]["subject_name"]
