import os
import time
import cv2
import numpy as np

from src.constant.constant import DATASET,IMG_EXT
from src.core.face_engine import app
from src.class_model.Student import Student

def build_gallery():

    embs, owners = [], []
    
    for person in sorted(os.listdir(DATASET)):
        folder = os.path.join(DATASET, person)
        if not os.path.isdir(folder):
            continue
        count = 0
        # file name
        for fname in sorted(os.listdir(folder)):
            if not fname.lower().endswith(IMG_EXT):
                continue
            img = cv2.imread(os.path.join(folder, fname))
            if img is None:
                print(f"  SKIPPED {person}/{fname}: cannot read image")
                continue
            h, w = img.shape[:2]
            if max(h, w) > 1280:                       # shrink big photos
                s = 1280 / max(h, w)
                img = cv2.resize(img, None, fx=s, fy=s)
            t = time.time()
            faces = app.get(img)
            # time = (time.time() - t) * 1000
            print(f"app.get took {(time.time() - t) * 1000:.0f} ms")
            
            if len(faces) != 1 or faces[0].det_score < 0.6:
                print(f"  SKIPPED {person}/{fname}: need exactly 1 clear face")
                continue
            embs.append(faces[0].normed_embedding)
            owners.append(person)
            name, std_id = person.split("-") # split name and id
            count += 1
        s = Student(name,id)

        # print("data: ",s.name,s.id)
        print(f"{person}: {count} images enrolled")
    if not embs:
        raise SystemExit("No faces enrolled. Check your dataset folder.")
    return np.stack(embs).astype(np.float32), owners
