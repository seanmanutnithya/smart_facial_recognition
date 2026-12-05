from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session as DbSession

from ai.core.face_engine import FaceEngine, get_face_engine
from config.database import get_db
from controller import people as ctl
from middleware.auth import get_current_user, require_admin
from models.tables import User
from service import people as svc
from validate.schemas import PersonCreate, PersonUpdate

router = APIRouter(prefix="/people", tags=["People"])


@router.get("")
def list_people(group_id: int | None = None, q: str | None = None,
                page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
                db: DbSession = Depends(get_db), _: User = Depends(get_current_user)):
    return svc.list_people(db, group_id, q, page, size)


@router.post("", status_code=201)
def create_person(body: PersonCreate, db: DbSession = Depends(get_db), admin: User = Depends(require_admin)):
    return svc.create_person(db, admin, body)


@router.get("/{person_id}")
def get_person(person_id: int, db: DbSession = Depends(get_db), _: User = Depends(get_current_user)):
    return svc.get_person_detail(db, person_id)


@router.put("/{person_id}")
def update_person(person_id: int, body: PersonUpdate, db: DbSession = Depends(get_db),
                  admin: User = Depends(require_admin)):
    return svc.update_person(db, admin, person_id, body)


@router.delete("/{person_id}", status_code=204)
def delete_person(person_id: int, db: DbSession = Depends(get_db), admin: User = Depends(require_admin)):
    svc.soft_delete_person(db, admin, person_id)


@router.post("/{person_id}/faces", status_code=201)
def enroll_faces(person_id: int, files: list[UploadFile] = File(...), db: DbSession = Depends(get_db),
                 admin: User = Depends(require_admin), engine: FaceEngine = Depends(get_face_engine)):
    return ctl.enroll(db, admin, person_id, files, engine)


@router.get("/{person_id}/photo")
def person_photo(person_id: int, db: DbSession = Depends(get_db), _: User = Depends(get_current_user)):
    return ctl.photo(db, person_id)
