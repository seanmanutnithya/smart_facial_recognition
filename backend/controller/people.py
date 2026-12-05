from pathlib import Path

from fastapi import UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session as DbSession

from ai.core.face_engine import FaceEngine
from helper.image import read_image
from models.tables import User
from service import people as svc
from utils.errors import AppError, not_found


def enroll(db: DbSession, user: User, person_id: int, files: list[UploadFile], engine: FaceEngine) -> dict:
    if not 1 <= len(files) <= 10:
        raise AppError(422, "VALIDATION_ERROR", "Send 1 to 10 photos (3-5 recommended)")
    images = [(f.filename, *read_image(f)) for f in files]
    return svc.enroll_faces(db, user, person_id, images, engine)


def photo(db: DbSession, person_id: int) -> FileResponse:
    p = svc.get_person(db, person_id)
    if not p.photo_path or not Path(p.photo_path).exists():
        raise not_found("Photo")
    return FileResponse(p.photo_path, media_type="image/jpeg")
