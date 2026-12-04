import cv2
import numpy as np
from src.core.face_engine import app as face_app
from src.core.live_recogntion import build_gallery, THRESHOLD
from src.helper.owner_splitter import owner_splitter

from fastapi import FastAPI

matrix, owners = build_gallery()
face_app.prepare(ctx_id=0, det_size=(640,640))

api = FastAPI()

@api.post("/recognize")
def img_recognition(img):
    """img is a BGR numpy array, as returned by cv2.imread or cv2.imdecode."""
    faces = []
    for face in face_app.get(img):
        scores = matrix @ face.normed_embedding
        best = int(np.argmax(scores))
        score = float(scores[best])
        if score >= THRESHOLD:
            name, student_id = owner_splitter(owners[best])
        else:
            name, student_id = "Unknown", None
        faces.append({"name": name, "student_id": student_id, "score": score})
    return faces


def recognize_path(path):
    img = cv2.imread(path)
    if img is None:
        raise ValueError(f"Cannot read image: {path}")
    return img_recognition(img)


def recognize_bytes(data: bytes):
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Invalid image data")
    return img_recognition(img)