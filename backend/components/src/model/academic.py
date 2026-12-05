from datetime import date, time

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    SmallInteger,
    String,
    Text,
    Time,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from components.src.config.database import Base


class Group(Base):
    """Class or department that groups people together."""

    __tablename__ = "groups"
    __table_args__ = (
        CheckConstraint(
            "group_type IN ('class', 'department')", name="ck_groups_group_type"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    group_type: Mapped[str] = mapped_column(String(20), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    member_links: Mapped[list["GroupMember"]] = relationship(
        back_populates="group", cascade="all, delete-orphan"
    )
    schedules: Mapped[list["Schedule"]] = relationship(back_populates="group")


class GroupMember(Base):
    """Many-to-many link between groups and persons."""

    __tablename__ = "group_members"
    __table_args__ = (Index("idx_group_members_person", "person_id"),)

    group_id: Mapped[int] = mapped_column(
        ForeignKey("groups.id", ondelete="CASCADE"), primary_key=True
    )
    person_id: Mapped[int] = mapped_column(
        ForeignKey("persons.id", ondelete="CASCADE"), primary_key=True
    )

    group: Mapped["Group"] = relationship(back_populates="member_links")
    person: Mapped["Person"] = relationship(back_populates="group_links")


class Subject(Base):
    """Course or subject taught in a schedule."""

    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    schedules: Mapped[list["Schedule"]] = relationship(back_populates="subject")


class AcademicYear(Base):
    """Academic year period (e.g., 2026-2027)."""

    __tablename__ = "academic_years"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)

    semesters: Mapped[list["Semester"]] = relationship(back_populates="academic_year")


class Semester(Base):
    """Semester belonging to an academic year."""

    __tablename__ = "semesters"

    id: Mapped[int] = mapped_column(primary_key=True)
    academic_year_id: Mapped[int] = mapped_column(
        ForeignKey("academic_years.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)

    academic_year: Mapped["AcademicYear"] = relationship(back_populates="semesters")
    schedules: Mapped[list["Schedule"]] = relationship(back_populates="semester")


class Schedule(Base):
    """Repeating weekly timetable rule."""

    __tablename__ = "schedules"
    __table_args__ = (
        CheckConstraint("weekday BETWEEN 1 AND 7", name="ck_schedules_weekday"),
        CheckConstraint("end_time > start_time", name="ck_schedules_time_range"),
        Index("idx_schedules_group_day", "group_id", "weekday"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id"), nullable=False)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False)
    teacher_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    semester_id: Mapped[int] = mapped_column(ForeignKey("semesters.id"), nullable=False)
    weekday: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    room: Mapped[str | None] = mapped_column(String(30), nullable=True)

    group: Mapped["Group"] = relationship(back_populates="schedules")
    subject: Mapped["Subject"] = relationship(back_populates="schedules")
    teacher: Mapped["User | None"] = relationship(back_populates="schedules")
    semester: Mapped["Semester"] = relationship(back_populates="schedules")
    sessions: Mapped[list["Session"]] = relationship(back_populates="schedule")


class Session(Base):
    """Single dated occurrence of a schedule."""

    __tablename__ = "sessions"
    __table_args__ = (
        CheckConstraint("status IN ('open', 'closed')", name="ck_sessions_status"),
        UniqueConstraint("schedule_id", "session_date", name="uq_sessions_schedule_date"),
        Index("idx_sessions_date", "session_date"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    schedule_id: Mapped[int] = mapped_column(ForeignKey("schedules.id"), nullable=False)
    session_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(
        String(10), nullable=False, server_default="open"
    )

    schedule: Mapped["Schedule"] = relationship(back_populates="sessions")
    attendance_records: Mapped[list["AttendanceRecord"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )
