import os
from datetime import datetime, timedelta

import cv2
import numpy as np
import psycopg
import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://postgres@127.0.0.1:5433/attendance_db")
os.environ["LOAD_AI_ON_STARTUP"] = "false"

from ai.core.face_engine import DetectedFace, get_face_engine  # noqa: E402
from config.settings import get_settings  # noqa: E402
from index import app  # noqa: E402
from utils.security import hash_password  # noqa: E402

PSQL_URL = get_settings().database_url.replace("+psycopg", "")
SEED = os.path.join(os.path.dirname(__file__), "..", "scripts", "seed.sql")


def vec(seed: int, noise: float = 0.0) -> np.ndarray:
    v = np.random.default_rng(seed).normal(size=512)
    if noise:
        v = v + np.random.default_rng(seed + 999).normal(size=512) * noise
    return (v / np.linalg.norm(v)).astype(np.float32)


def face(seed: int, **kw) -> DetectedFace:
    d = dict(embedding=vec(seed), det_score=0.99, size=200, sharpness=500.0)
    d.update(kw)
    return DetectedFace(**d)


class FakeEngine:
    """Replaces InsightFace in tests: returns whatever faces the test sets."""
    def __init__(self):
        self.faces: list[DetectedFace] = []

    def load(self): ...
    def analyze(self, img): return list(self.faces)


JPEG = cv2.imencode(".jpg", np.zeros((120, 120, 3), np.uint8))[1].tobytes()


def img_file(name="f.jpg", field="image"):
    return (field, (name, JPEG, "image/jpeg"))


@pytest.fixture
def db():
    with psycopg.connect(PSQL_URL, autocommit=True) as conn:
        conn.execute(open(SEED).read())                      # fresh seed for every test
        h = hash_password("pass1234")
        conn.execute("UPDATE users SET password_hash = %s", (h,))
        yield conn


@pytest.fixture
def engine():
    eng = FakeEngine()
    app.dependency_overrides[get_face_engine] = lambda: eng
    yield eng
    app.dependency_overrides.clear()


@pytest.fixture
def client(db, engine):
    return TestClient(app)


def login(client, username):
    r = client.post("/api/v1/auth/login", json={"username": username, "password": "pass1234"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def admin(client): return login(client, "admin")


@pytest.fixture
def teacher(client): return login(client, "teacher1")


@pytest.fixture
def today_sessions(db, client, teacher):
    """Create schedules around 'now' (local time) so scan time-windows are deterministic.
    Returns {'present': id, 'late': id, 'other_teacher': id}."""
    tz = get_settings().tz
    now = datetime.now(tz)
    if not (timedelta(minutes=45) < timedelta(hours=now.hour, minutes=now.minute) < timedelta(hours=22)):
        pytest.skip("time-window tests need local time between 00:45 and 22:00")
    wd = now.isoweekday()
    t = lambda mins: (now + timedelta(minutes=mins)).strftime("%H:%M:%S")
    rows = [("present", 2, -2, 90), ("late", 2, -35, 20), ("other_teacher", 1, -2, 90)]
    for key, teacher_id, s, e in rows:
        db.execute("""INSERT INTO schedules (group_id, subject_id, teacher_id, semester_id, weekday,
                      start_time, end_time, room) VALUES (1, 1, %s, 1, %s, %s, %s, %s)""",
                   (teacher_id, wd, t(s), t(e), key))
    admin_h = login(client, "admin")
    sessions = client.get("/api/v1/sessions", headers=admin_h).json()
    return {s["room"]: s["id"] for s in sessions}
