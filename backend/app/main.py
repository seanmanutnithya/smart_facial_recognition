from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.v1 import academic, attendance, auth, groups, people, schedules
from app.core.config import settings
from app.core.database import get_db


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Load heavy resources (AI model) once at startup."""
    from app.ai.face_recognizer import FaceRecognizer
    FaceRecognizer.get_instance()   # warms up the model singleton
    yield
    # (optional teardown goes here)


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

# --- Register all API routers ---
app.include_router(auth.router,       prefix="/api/v1")
app.include_router(people.router,     prefix="/api/v1")
app.include_router(groups.router,     prefix="/api/v1")
app.include_router(academic.router,   prefix="/api/v1")
app.include_router(schedules.router,  prefix="/api/v1")
app.include_router(attendance.router, prefix="/api/v1")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Smart Facial Recognition Attendance API is running!"}


@app.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
