import cv2
import onnxruntime as ort
import numpy as np

from insightface.app import FaceAnalysis

_Orig = ort.InferenceSession
def _limited(*args, **kwargs):
    so = kwargs.get('sess_options') or ort.SessionOptions()
    so.intra_op_num_threads = 4     # try 2-6
    so.inter_op_num_threads = 1
    kwargs['sess_options'] = so
    return _Orig(*args, **kwargs)
ort.InferenceSession = _limited

try:
    ort.preload_dlls()          # helps find the pip-installed CUDA/cuDNN libraries
except Exception:
    pass

available = ort.get_available_providers()
providers = [p for p in ('CUDAExecutionProvider', 'CPUExecutionProvider') if p in available]

app = FaceAnalysis(
    name='buffalo_l',
    allowed_modules=['detection', 'recognition'],
    providers=providers,
)
app.prepare(ctx_id=0, det_thresh=0.5, det_size=(640, 640))
app.get(np.zeros((640, 640, 3), dtype=np.uint8))

# confirm what is really being used
for name, model in app.models.items():
    print(name, model.session.get_providers())
    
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

def get_embedding_with_score(image_bytes: bytes) -> tuple[list[float] | None, float, str | None]:
    """Returns (embedding_list, quality_score, error)"""
    img = decode(image_bytes)
    if img is None: 
        return None, 0.0, "INVALID_IMAGE"

    faces = app.get(img)
    if len(faces) == 0: return None,0.0,"NO_FACE_DETECTED"
    if len(faces) > 1: return None,0.0, "MULTIPLE_FACES"

    face = faces[0]
    score = float(face.det_score)
    if score < 0.6 : return None, score, "LOW_QUALITY_IMAGE"

    return face.normed_embedding.tolist(),score,None