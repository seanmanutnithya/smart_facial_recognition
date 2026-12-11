import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

DATASET = os.getenv("FACE_DIR", str(Path(__file__).resolve().parents[2] / "../face"))  # face dir for feed to ai
THRESHOLD = 0.55          # 0.15 is too low: strangers will match. Tune with on-screen scores.
CAMERA_SOURCE = os.getenv("CAMERA_SOURCE", "0")  # webcam index ("0") or phone stream URL (e.g. "http://<iphone-ip>:4747/video")
SCALE = 0.8              # detect on a scaled frame
IMG_EXT = (".jpg", ".jpeg", ".png")
RECOG_PER_SEC = 5
CAMERA_INDEX = 0
CAMERA_FLIP = (os.getenv("CAMERA_FLIP") or "none").lower()   # none, h, v, both, cw, ccw
