import cv2
import numpy as np
from fastapi import FastAPI, UploadFile, File,HTTPException
from src.core.face_engine import app as face_app, get_embedding, get_embedding_with_score
from src.core.live_recogntion import build_gallery
from src.helper.owner_splitter import owner_splitter
from src.constant.constant import THRESHOLD
api = FastAPI()

matrix, owners = build_gallery()

face_app.prepare(ctx_id=0,det_size=(640,640))

@api.post("/embed")
def embed(image: UploadFile = File(...)):
    image_bytes = image.file.read()
    embedding, quality_score,error = get_embedding_with_score(image_bytes)

    if error in ("INVALID_IMAGE","NO_FACE_DETECTED"):
        return {
            "has_face":False,
            "quality_score":0.0,
            "embedding":None,
            "error":error,
        }
    if error is not None:
        return {
            "has_face":True,
            "quality_score":quality_score,
            "embedding":None,
        }
    return {
        "has face":True,
        "quality_score":quality_score,
        "embedding":embedding,
        "error":None
    }

@api.post("/recognize")
def recognize(image: UploadFile = File(...)) :
    data = np.frombuffer(image.file.read(),np.uint8)
    img = cv2.imdecode(data,cv2.IMREAD_COLOR)
    if img is None :
        raise HTTPException(status_code=400,detail="INVALIDE_IMAGE")

    faces=[]
    for face in face_app.get(img):
        scores = matrix @ face.normed_embedding
        best = int(np.argmax(scores))
        score = float(scores[best])
        if score >= THRESHOLD :
            name, student_id = owner_splitter(owners[best])
        else :
            name,student_id = "Unknown",None
        faces.append({"name":name,"student_id":student_id,"score":score})

    return {"faces": faces}


