import os
import httpx
from fastapi import APIRouter, UploadFile, File, HTTPException

router = APIRouter(prefix="/recognize", tags=["recognize"])
AI_URL = os.getenv("AI_URL", "http://127.0.0.1:8001")

@router.post("")
async def recognize(image: UploadFile = File(...)):
    content = await image.read()
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(
                f"{AI_URL}/recognize",
                files={"image": (image.filename, content, image.content_type)},
            )
        r.raise_for_status()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="AI service unavailable")
    return r.json()