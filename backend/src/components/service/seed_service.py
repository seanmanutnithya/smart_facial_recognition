from datetime import date, time

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.components.config.database import SessionLocal
from src.components.helper.security import SecurityService
from src.components.models import (
    AcademicYear,
    Group,
    GroupMember,
    Person,
    Schedule,
    Semester,
    Session as ClassSession,
    Subject,
    User,
)


def seed_database(db: Session) -> None:
    """Insert initial development data if it does not already exist."""
    admin = db.scalar(select(User).where(User.username == "admin"))
    if admin is None:
        admin = User(
            username="admin",
            password_hash=SecurityService.hash_password("admin123"),
            full_name="System Admin",
            role="admin",
        )
        db.add(admin)
    elif not admin.password_hash.startswith("$argon2"):
        admin.password_hash = SecurityService.hash_password("admin123")

    teacher = db.scalar(select(User).where(User.username == "teacher1"))
    if teacher is None:
        teacher = User(
            username="teacher1",
            password_hash=SecurityService.hash_password("teacher123"),
            full_name="Mr. Sokha",
            role="teacher",
        )
        db.add(teacher)
    elif not teacher.password_hash.startswith("$argon2"):
        teacher.password_hash = SecurityService.hash_password("teacher123")
    db.flush()

    year = db.scalar(select(AcademicYear).where(AcademicYear.name == "2026-2027"))
    if year is None:
        year = AcademicYear(
            name="2026-2027",
            start_date=date(2026, 10, 1),
            end_date=date(2027, 7, 31),
        )
        db.add(year)
        db.flush()

    semester = db.scalar(
        select(Semester).where(
            Semester.academic_year_id == year.id, Semester.name == "Semester 1"
        )
    )
    if semester is None:
        semester = Semester(
            academic_year_id=year.id,
            name="Semester 1",
            start_date=date(2026, 10, 1),
            end_date=date(2027, 2, 28),
        )
        db.add(semester)
        db.flush()

    group = db.scalar(select(Group).where(Group.name == "CS-Y3-A"))
    if group is None:
        group = Group(
            name="CS-Y3-A",
            group_type="class",
            description="Computer Science Year 3 Class A",
        )
        db.add(group)
        db.flush()

    subject = db.scalar(select(Subject).where(Subject.code == "OOP-301"))
    if subject is None:
        subject = Subject(code="OOP-301", name="Object-Oriented Programming")
        db.add(subject)
        db.flush()

    sample_students = [
        ("ITC-2026-0001", "Sok Dara"),
        ("ITC-2026-0002", "Chan Bopha"),
    ]
    for code, full_name in sample_students:
        person = db.scalar(select(Person).where(Person.code == code))
        if person is None:
            person = Person(code=code, full_name=full_name, person_type="student")
            db.add(person)
            db.flush()

        link = db.get(GroupMember, (group.id, person.id))
        if link is None:
            db.add(GroupMember(group_id=group.id, person_id=person.id))

    schedule = db.scalar(
        select(Schedule).where(
            Schedule.group_id == group.id,
            Schedule.subject_id == subject.id,
            Schedule.semester_id == semester.id,
        )
    )
    if schedule is None:
        today = date.today()
        schedule = Schedule(
            group_id=group.id,
            subject_id=subject.id,
            teacher_id=teacher.id,
            semester_id=semester.id,
            weekday=today.isoweekday(),
            start_time=time(8, 0),
            end_time=time(10, 0),
            room="Room 101",
        )
        db.add(schedule)
        db.flush()

    today = date.today()
    session_obj = db.scalar(
        select(ClassSession).where(
            ClassSession.schedule_id == schedule.id,
            ClassSession.session_date == today,
        )
    )
    if session_obj is None:
        db.add(ClassSession(schedule_id=schedule.id, session_date=today, status="open"))

    db.commit()
    print("Seed data inserted successfully!")


if __name__ == "__main__":
    with SessionLocal() as db:
        seed_database(db)
