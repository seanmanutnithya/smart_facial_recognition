from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from components.src.config.config import settings
from components.src.config.database import get_db
from components.src.helper.face_recognizer import FaceRecognizer
from components.src.middleware.cors import setup_cors
from components.src.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Load heavy resources (AI model) once at startup."""
    FaceRecognizer.get_instance()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

setup_cors(app)
app.include_router(api_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Smart Facial Recognition Attendance API is running!"}


@app.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
