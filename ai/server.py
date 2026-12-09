import cv2
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from src.core.face_engine import app as face_app
from src.core.live_recogntion import build_gallery, THRESHOLD
from src.helper.owner_splitter import owner_splitter

api = FastAPI()

matrix, owners = build_gallery()               # load once at startup
face_app.prepare(ctx_id=0, det_size=(640, 640))

@api.post("/recognize")
def recognize(image: UploadFile = File(...)):
    data = np.frombuffer(image.file.read(), np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image")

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
 
    return {"faces": faces}