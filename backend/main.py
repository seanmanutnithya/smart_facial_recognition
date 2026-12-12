import os

from fastapi import FastAPI, APIRouter
from src.router import recognize_route

router = APIRouter(prefix="/api/v1")
app = FastAPI()
app.include_router(recognize_route.router, prefix="/api/v1")
@app.get('/')
def root(): return "root api"


