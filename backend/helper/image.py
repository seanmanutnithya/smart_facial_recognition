import cv2
import numpy as np
from fastapi import UploadFile

from config.settings import get_settings
from utils.errors import AppError

_ALLOWED = {"image/jpeg", "image/png", "image/webp"}
_MAX_SIDE = 1280


def read_image(file: UploadFile) -> tuple[np.ndarray, bytes]:
    """Validate an upload and return (BGR array, original bytes)."""
    if file.content_type not in _ALLOWED:
        raise AppError(422, "VALIDATION_ERROR", "Image must be JPEG, PNG or WebP")
    data = file.file.read(get_settings().max_upload_mb * 1024 * 1024 + 1)
    if len(data) > get_settings().max_upload_mb * 1024 * 1024:
        raise AppError(413, "FILE_TOO_LARGE", f"Max {get_settings().max_upload_mb} MB")
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise AppError(422, "VALIDATION_ERROR", "Cannot decode image")
    h, w = img.shape[:2]
    if max(h, w) > _MAX_SIDE:
        scale = _MAX_SIDE / max(h, w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)))
    return img, data
