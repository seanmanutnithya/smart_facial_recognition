import time
import threading
import cv2
from src.constant.constant import CAMERA_FLIP

def parse_source(value):
    """'0' -> 0 (webcam index); a URL stays a string."""
    return int(value) if str(value).isdigit() else value
    
def _transform(frame):
        if CAMERA_FLIP == "h":
            return cv2.flip(frame, 1)                       # mirror left-right
        if CAMERA_FLIP == "v":
            return cv2.flip(frame, 0)                       # upside down
        if CAMERA_FLIP == "both":
            return cv2.flip(frame, -1)                      # rotate 180 degrees
        if CAMERA_FLIP == "cw":
            return cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
        if CAMERA_FLIP == "ccw":
            return cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)
        return frame

class Camera_stream:
    """Reads frames in a background thread so we always have the newest one."""
    def __init__(self, source=0, width=640, height=640):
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
                f = _transform(f)
                with self.lock:
                    self.frame = f
                    self.last_frame_time = time.time()
                continue

    def read(self):
        return self.frame

    def stop(self):
        self.running = False
        time.sleep(0.1)
        self.cap.release()

