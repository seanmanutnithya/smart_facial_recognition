from datetime import date, time, datetime

from pydantic import BaseModel, ConfigDict


# --- Subject ---
class SubjectCreate(BaseModel):
    code: str
    name: str


class SubjectUpdate(BaseModel):
    code: str | None = None
    name: str | None = None


class SubjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str


# --- Academic Year ---
class AcademicYearCreate(BaseModel):
    name: str
    start_date: date
    end_date: date


class AcademicYearOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    start_date: date
    end_date: date


# --- Semester ---
class SemesterCreate(BaseModel):
    academic_year_id: int
    name: str
    start_date: date
    end_date: date


class SemesterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    academic_year_id: int
    name: str
    start_date: date
    end_date: date


# --- Schedule ---
class ScheduleCreate(BaseModel):
    group_id: int
    subject_id: int
    teacher_id: int | None = None
    semester_id: int
    weekday: int
    start_time: time
    end_time: time
    room: str | None = None


class ScheduleUpdate(BaseModel):
    teacher_id: int | None = None
    weekday: int | None = None
    start_time: time | None = None
    end_time: time | None = None
    room: str | None = None


class ScheduleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    group_id: int
    subject_id: int
    teacher_id: int | None
    semester_id: int
    weekday: int
    start_time: time
    end_time: time
    room: str | None

    # Nested info for display
    group_name: str | None = None
    subject_name: str | None = None
    teacher_name: str | None = None


# --- Session ---
class SessionCreate(BaseModel):
    schedule_id: int
    session_date: date


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    schedule_id: int
    session_date: date
    status: str

    # Nested info for display
    group_name: str | None = None
    subject_name: str | None = None
    teacher_name: str | None = None
    start_time: time | None = None
    end_time: time | None = None
    room: str | None = None
