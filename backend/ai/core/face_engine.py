"""Face detection + embedding (InsightFace). The model is loaded once, lazily."""
from dataclasses import dataclass

import cv2
import numpy as np

from config.settings import get_settings


@dataclass
class DetectedFace:
    embedding: np.ndarray   # L2-normalised, length = EMBEDDING_DIM
    det_score: float        # detector confidence 0..1
    size: int               # shortest side of the face box, pixels
    sharpness: float        # Laplacian variance of the face crop

    def quality_problem(self) -> str | None:
        s = get_settings()
        if self.size < s.min_face_size:
            return "face_too_small"
        if self.det_score < s.min_det_score:
            return "low_detection_score"
        if self.sharpness < s.min_sharpness:
            return "blurry"
        return None


class FaceEngine:
    def __init__(self, model_name: str = "buffalo_l", det_size: tuple[int, int] = (640, 640)):
        self.model_name, self.det_size, self._app = model_name, det_size, None

    def load(self) -> None:
        if self._app is None:
            from insightface.app import FaceAnalysis  # heavy import, done lazily
            app = FaceAnalysis(name=self.model_name, providers=["CPUExecutionProvider"])
            app.prepare(ctx_id=-1, det_size=self.det_size)
            self._app = app

    def analyze(self, img_bgr: np.ndarray) -> list[DetectedFace]:
        self.load()
        out = []
        for f in self._app.get(img_bgr):
            x1, y1, x2, y2 = [int(v) for v in f.bbox]
            x1, y1 = max(x1, 0), max(y1, 0)
            crop = img_bgr[y1:y2, x1:x2]
            sharp = 0.0
            if crop.size:
                sharp = float(cv2.Laplacian(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
            out.append(DetectedFace(
                embedding=np.asarray(f.normed_embedding, dtype=np.float32),
                det_score=float(f.det_score),
                size=min(x2 - x1, y2 - y1),
                sharpness=sharp,
            ))
        return out


_engine: FaceEngine | None = None


def get_face_engine() -> FaceEngine:
    """FastAPI dependency (tests override it with a fake)."""
    global _engine
    if _engine is None:
        _engine = FaceEngine()
    return _engine
