import os
import cv2
from src.core.face_engine import app

folder = "dataset/vicheka"
os.makedirs("debug_out", exist_ok=True)

for fname in sorted(os.listdir(folder)):
    img = cv2.imread(os.path.join(folder, fname))
    if img is None:
        print(f"{fname}: CANNOT READ")
        continue
    h, w = img.shape[:2]
    faces = app.get(img)
    info = [(round(float(f.det_score), 2),
             int(f.bbox[2] - f.bbox[0]), int(f.bbox[3] - f.bbox[1])) for f in faces]
    print(f"{fname}: image {w}x{h}, faces: {len(faces)}, (score, face_w, face_h): {info}")
    for f in faces:
        x1, y1, x2, y2 = f.bbox.astype(int)
        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 3)
    cv2.imwrite(f"debug_out/{fname}", img)