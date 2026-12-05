from datetime import date

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session as DbSession

from ai.core.face_engine import FaceEngine, get_face_engine
from config.database import get_db
from controller import attendance as ctl
from middleware.auth import get_current_user
from models.tables import User
from service import attendance as svc
from validate.schemas import AttendancePatch, ManualAttendanceIn

router = APIRouter(tags=["Attendance"])


@router.get("/sessions")
def list_sessions(date: date | None = None, group_id: int | None = None,
                  db: DbSession = Depends(get_db), user: User = Depends(get_current_user)):
    return svc.list_sessions(db, user, date, group_id)


@router.post("/sessions/{session_id}/close")
def close_session(session_id: int, db: DbSession = Depends(get_db), user: User = Depends(get_current_user)):
    return svc.close_session(db, user, session_id)


@router.post("/attendance/scan")
def scan(image: UploadFile = File(...), session_id: int = Form(...), db: DbSession = Depends(get_db),
         user: User = Depends(get_current_user), engine: FaceEngine = Depends(get_face_engine)):
    return ctl.scan(db, user, session_id, image, engine)


@router.get("/attendance")
def list_attendance(session_id: int, db: DbSession = Depends(get_db), user: User = Depends(get_current_user)):
    return svc.list_attendance(db, user, session_id)


@router.patch("/attendance/{record_id}")
def patch_attendance(record_id: int, body: AttendancePatch, db: DbSession = Depends(get_db),
                     user: User = Depends(get_current_user)):
    return svc.patch_attendance(db, user, record_id, body.status)


@router.post("/attendance/manual", status_code=201)
def manual_attendance(body: ManualAttendanceIn, db: DbSession = Depends(get_db),
                      user: User = Depends(get_current_user)):
    return svc.manual_attendance(db, user, body.session_id, body.person_id, body.status)
