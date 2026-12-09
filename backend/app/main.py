"""Face matching API (spec 9.3). People are kept in memory for the demo:
swap PEOPLE / CHECKED for PostgreSQL (+ pgvector) when you are ready."""
import datetime as dt
import io

import numpy as np
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from insightface.app import FaceAnalysis
from PIL import Image

app = FastAPI(title="Smart Facial Recognition")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

fa = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
fa.prepare(ctx_id=-1, det_size=(640, 640))

THRESHOLD = 0.45      # cosine similarity needed to accept a match: tune on your own photos
MIN_FACE_SCORE = 0.5  # below this the image is too blurry / dark

PEOPLE: dict[int, dict] = {}                 # id -> {code, name, group, embs}
SESSIONS = {1: {"subject": "Mathematics", "group": "CS-Y3-A"}}
CHECKED: dict[tuple[int, int], str] = {}     # (session_id, person_id) -> time


def embed(data: bytes):
    """Return (embedding, detection score) of the biggest face, or (None, 0)."""
    img = np.array(Image.open(io.BytesIO(data)).convert("RGB"))[:, :, ::-1]  # RGB -> BGR
    faces = fa.get(img)
    if not faces:
        return None, 0.0
    f = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
    return f.normed_embedding, float(f.det_score)


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "people": len(PEOPLE)}


@app.post("/api/v1/people")
async def enroll(code: str = Form(...), name: str = Form(...), group: str = Form(...),
                 images: list[UploadFile] = File(...)):
    """Enrollment: send 3-5 clear face photos of one person."""
    embs = []
    for im in images:
        e, score = embed(await im.read())
        if e is not None and score >= MIN_FACE_SCORE:
            embs.append(e)
    pid = len(PEOPLE) + 1
    PEOPLE[pid] = {"code": code, "name": name, "group": group, "embs": embs}
    return {"id": pid, "faces_saved": len(embs)}


@app.post("/api/v1/attendance/scan")
async def scan(session_id: int = Form(...), image: UploadFile = File(...)):
    e, score = embed(await image.read())
    if e is None:
        return {"result": "no_face"}
    if score < MIN_FACE_SCORE:
        return {"result": "low_quality"}

    best_id, best = None, -1.0
    for pid, p in PEOPLE.items():             # embeddings are normalised -> dot = cosine
        for pe in p["embs"]:
            s = float(np.dot(e, pe))
            if s > best:
                best_id, best = pid, s
    if best_id is None or best < THRESHOLD:
        return {"result": "unknown", "confidence": best}

    p = PEOPLE[best_id]
    person = {"id": best_id, "code": p["code"], "name": p["name"], "group": p["group"]}
    if p["group"] != SESSIONS[session_id]["group"]:
        return {"result": "not_in_session_group", "person": person}
    key = (session_id, best_id)
    if key in CHECKED:
        return {"result": "already_checked_in", "person": person}
    CHECKED[key] = dt.datetime.now().isoformat()
    return {"result": "recognized", "person": person, "confidence": best}
