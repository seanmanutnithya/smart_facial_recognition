from fastapi import FastAPI, APIRouter
from src.router import record_route,recognize

router = APIRouter(prefix="/api/v1")
app = FastAPI()

app.include_router(record_route.router,prefix="/api/v1")
app.include_router(recognize.router, prefix="/api/v1")
@app.get('/')
def root(): return "root api"

