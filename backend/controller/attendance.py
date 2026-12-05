from fastapi import UploadFile
from sqlalchemy.orm import Session as DbSession

from ai.core.face_engine import FaceEngine
from helper.image import read_image
from models.tables import User
from service import attendance as svc


def scan(db: DbSession, user: User, session_id: int, image: UploadFile, engine: FaceEngine) -> dict:
    img, _ = read_image(image)        # frame is processed in memory and discarded (privacy rule)
    return svc.scan(db, user, session_id, img, engine)
