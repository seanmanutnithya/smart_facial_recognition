from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ai.core.face_engine import get_face_engine
from config.settings import get_settings
from router import attendance, auth, people
from utils.errors import register_error_handlers


@asynccontextmanager
async def lifespan(_: FastAPI):
    if get_settings().load_ai_on_startup:
        get_face_engine().load()      # load the model ONCE at startup, not per request
    yield


app = FastAPI(title="Smart Facial Recognition Attendance API", version="1.0.0", lifespan=lifespan)
origins = [o.strip() for o in get_settings().cors_origins.split(",")]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])
register_error_handlers(app)

api = APIRouter(prefix="/api/v1")
api.include_router(auth.router)
api.include_router(people.router)
api.include_router(attendance.router)
app.include_router(api)


@app.get("/health")
def health():
    return {"status": "ok"}
