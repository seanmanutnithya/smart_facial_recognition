from datetime import date

from pydantic import BaseModel, ConfigDict


class AttendanceRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    person_id: int
    status: str
    method: str
    confidence: float | None
    changed_by: int | None

    # Nested display info
    person_name: str | None = None
    person_code: str | None = None


class AttendanceManualUpdate(BaseModel):
    status: str  # 'present' | 'late' | 'absent' | 'excused'


class ScanResponse(BaseModel):
    status: str
    person: dict | None
    message: str


class FaceEnrollResponse(BaseModel):
    enrolled: int   # number of embeddings saved
    skipped: int    # number of images rejected (no face / low quality)


class ReportPersonOut(BaseModel):
    person_id: int
    person_code: str
    person_name: str
    total_sessions: int
    present: int
    late: int
    absent: int
    excused: int
    attendance_rate: float   # (present + late) / total_sessions * 100


class ReportOut(BaseModel):
    group_id: int
    group_name: str
    semester_id: int
    semester_name: str
    persons: list[ReportPersonOut]
