import  os
from pathlib import Path
DATASET = (str(Path(__file__).resolve().parents[2] / "../face")) # face dir for feed to ai
THRESHOLD = 0.4          # 0.15 is too low: strangers will match. Tune with on-screen scores.
CAMERA_INDEX = 0
SCALE = 0.8              # detect on a half-size frame
IMG_EXT = (".jpg", ".jpeg", ".png")
RECOG_PER_SEC = 5