import time
import threading
import cv2
import numpy as np
from datetime import datetime

from src.core.face_engine import app
from src.class_model.Camera_stream import Camera_stream
from src.class_model.Record import Record
from src.helper.owner_splitter import owner_splitter
from src.core.build_gallery import build_gallery
from src.constant.constant import CAMERA_INDEX,RECOG_PER_SEC,SCALE,THRESHOLD

def live_recognition():
    # owner folder name
    # attendance obj
    matrix, owners = build_gallery()
    app.prepare(ctx_id=0, det_size=(320, 320))          # smaller size for live video
    attendance = {n: {"present": False, "time": None} for n in set(owners)}

    cam = Camera_stream(CAMERA_INDEX)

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
                        if hits[name] >=3 and not attendance[name]['present'] :
                            now = datetime.now()
                            attendance[name] = {"present" : True,"time":now.strftime("%H:%M:%S")}

                            stu_name,stu_id = owner_splitter(name)

                            track_time= datetime.now().strftime("%H:%M:%S")
                            date = now.date().isoformat()
                            
                            rec = Record(stu_name,stu_id,"Present",date,track_time)
                            print("record: ",rec)
                            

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


