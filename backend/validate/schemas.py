from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, Field


class LoginIn(BaseModel):
    username: str
    password: str


class RefreshIn(BaseModel):
    refresh_token: str


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    role: str


class PersonCreate(BaseModel):
    code: str = Field(min_length=1, max_length=30)
    full_name: str = Field(min_length=1, max_length=100)
    date_of_birth: date | None = None
    person_type: Literal["student", "employee"]
    group_ids: list[int] = []


class PersonUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=100)
    date_of_birth: date | None = None
    person_type: Literal["student", "employee"] | None = None


class AttendancePatch(BaseModel):
    status: Literal["present", "late", "absent", "excused"]


class ManualAttendanceIn(BaseModel):
    session_id: int
    person_id: int
    status: Literal["present", "late", "absent", "excused"]
