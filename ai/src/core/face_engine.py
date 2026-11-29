import cv2
import numpy as np
from insightface.app import FaceAnalysis

app = FaceAnalysis(
    name="buffalo_l",
    allowed_modules=["detection", "recognition"],   # skip landmarks and gender/age models
    providers=["CPUExecutionProvider"],
)
app.prepare(ctx_id=0, det_size=(640,640))

def decode(image_bytes: bytes):
    arr = np.frombuffer(image_bytes, np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)

def get_embedding(image_bytes: bytes):
    """Returns (embedding, error). Embedding is a normalized 512-d vector."""
    img = decode(image_bytes)
    if img is None:
        return None, "INVALID_IMAGE"
    faces = app.get(img)
    if len(faces) == 0:
        return None, "NO_FACE_DETECTED"
    if len(faces) > 1:
        return None, "MULTIPLE_FACES"
    face = faces[0]
    if face.det_score < 0.6:
        return None, "LOW_QUALITY_IMAGE"
    return face.normed_embedding, None