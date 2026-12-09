import time
import threading
import cv2


def parse_source(value):
    """'0' -> 0 (webcam index); a URL stays a string."""
    s = str(value).strip()
    return int(s) if s.isdigit() else s


class Camera_stream:
    """Reads frames in a background thread so we always have the newest one."""

    def __init__(self, source=0, width=640, height=480, reconnect=True):
        self.source = parse_source(source)
        self.width, self.height = width, height
        self.reconnect = reconnect
        self.is_url = isinstance(self.source, str)

        self.frame = None
        self.last_frame_time = 0.0
        self.lock = threading.Lock()
        self.running = True

        self.cap = self._open()
        self.opened = self.cap.isOpened()
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def _open(self):
        cap = cv2.VideoCapture(self.source)
        if not self.is_url:      # these settings only apply to local webcams
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        return cap

    def _loop(self):
        while self.running:
            ok, f = self.cap.read()
            if ok:
                with self.lock:
                    self.frame = f
                    self.last_frame_time = time.time()
                continue

            # read failed: don't spin the CPU, and try to reconnect
            time.sleep(0.5)
            if self.reconnect and self.running:
                self.cap.release()
                self.cap = self._open()

    def read(self):
        with self.lock:
            return None if self.frame is None else self.frame.copy()

    def is_fresh(self, max_age=2.0):
        """False if no new frame arrived recently (phone disconnected, Wi-Fi lost)."""
        return (time.time() - self.last_frame_time) < max_age

    def stop(self):
        self.running = False
        self.thread.join(timeout=2)
        self.cap.release()