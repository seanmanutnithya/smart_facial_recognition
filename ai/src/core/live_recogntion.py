import os
import time
import threading
import cv2
import numpy as np
from datetime import datetime
from src.core.face_engine import app

from pathlib import Path


DATASET = os.getenv("FACE_DIR", str(Path(__file__).resolve().parents[2] / "../face"))
THRESHOLD = 0.4          # 0.15 is too low: strangers will match. Tune with on-screen scores.
CAMERA_INDEX = 0
SCALE = 0.5              # detect on a half-size frame
IMG_EXT = (".jpg", ".jpeg", ".png")
RECOG_PER_SEC = 5



class CameraStream:
    """Reads frames in a background thread so we always have the newest one."""
    def __init__(self, source=0, width=640, height=480):
        self.cap = cv2.VideoCapture(source)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.opened = self.cap.isOpened()
        self.frame = None
        self.running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while self.running:
            ok, f = self.cap.read()
            if ok:
                self.frame = f

    def read(self):
        return self.frame

    def stop(self):
        self.running = False
        time.sleep(0.1)
        self.cap.release()


def build_gallery():
    embs, owners = [], []
    for person in sorted(os.listdir(DATASET)):
        folder = os.path.join(DATASET, person)
        if not os.path.isdir(folder):
            continue
        count = 0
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
            print(f"app.get took {(time.time() - t) * 1000:.0f} ms")
            if len(faces) != 1 or faces[0].det_score < 0.6:
                print(f"  SKIPPED {person}/{fname}: need exactly 1 clear face")
                continue
            embs.append(faces[0].normed_embedding)
            owners.append(person)
            count += 1
        print(f"{person}: {count} images enrolled")
    if not embs:
        raise SystemExit("No faces enrolled. Check your dataset folder.")
    return np.stack(embs).astype(np.float32), owners


def main():
    matrix, owners = build_gallery()
    app.prepare(ctx_id=0, det_size=(320, 320))          # smaller size for live video

    attendance = {n: {"present": False, "time": None} for n in set(owners)}

    cam = CameraStream(CAMERA_INDEX)
    if not cam.opened:
        raise SystemExit("Cannot open camera. Try a different CAMERA_INDEX.")
    while cam.read() is None:
        time.sleep(0.01)

    results = []
    lock = threading.Lock()

    def recognition_loop():
        nonlocal results
        period = 1 / RECOG_PER_SEC
        hits = {}
        while cam.running:
            t0 = time.time()
            frame = cam.read()
            if frame is not None:
                small = cv2.resize(frame, None, fx=SCALE, fy=SCALE)
               
                seen = set()
                new = []
                for face in app.get(small):
                    scores = matrix @ face.normed_embedding
                    best = int(np.argmax(scores))
                    score = float(scores[best])
                    name = owners[best] if score >= THRESHOLD else "Unknown"

                    if name != "Unknown":
                        seen.add(name)
                        hits[name] = hits.get(name, 0) + 1
                        if hits[name] >= 3 and not attendance[name]["present"]:
                            attendance[name] = {"present": True, "time": datetime.now().strftime("%H:%M:%S")}
                            print(f"Attendance marked: {name} at {attendance[name]['time']}")

                    new.append(((face.bbox / SCALE).astype(int), name, score))

                for n in list(hits):          # reset anyone not seen in this pass
                    if n not in seen:
                        hits[n] = 0
                with lock:
                    results = new
            time.sleep(max(0.0, period - (time.time() - t0)))
   
    threading.Thread(target=recognition_loop, daemon=True).start()

    print("Camera started. Press 'q' to quit.")
    prev = time.time()
    while True:
        frame = cam.read().copy()
        with lock:
            current = list(results)

        for (x1, y1, x2, y2), name, score in current:
            color = (0, 200, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.rectangle(frame, (x1, y1 - 28), (x2, y1), color, -1)
            cv2.putText(frame, f"{name} ({score:.2f})", (x1 + 4, y1 - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        now = time.time()
        cv2.putText(frame, f"FPS: {1 / max(now - prev, 1e-6):.0f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        prev = now

        cv2.imshow("Face Recognition", frame)
        if cv2.waitKey(20) & 0xFF == ord("q"):
            break

    cam.stop()
    try:
        while True :
            ...
    finally :
        cam.stop()
        cv2.destroyAllWindows()


