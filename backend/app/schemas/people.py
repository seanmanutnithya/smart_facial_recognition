from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


# --- Person ---
class PersonCreate(BaseModel):
    code: str
    full_name: str
    date_of_birth: date | None = None
    person_type: str = "student"


class PersonUpdate(BaseModel):
    full_name: str | None = None
    date_of_birth: date | None = None
    person_type: str | None = None


class PersonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    full_name: str
    date_of_birth: date | None
    person_type: str
    photo_path: str | None
    is_deleted: bool
    created_at: datetime
    updated_at: datetime


# --- Group ---
class GroupCreate(BaseModel):
    name: str
    group_type: str = "class"
    description: str | None = None


class GroupUpdate(BaseModel):
    name: str | None = None
    group_type: str | None = None
    description: str | None = None


class GroupOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    group_type: str
    description: str | None


class GroupMemberAdd(BaseModel):
    person_ids: list[int]


class GroupMemberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    person_id: int
    full_name: str
    code: str
