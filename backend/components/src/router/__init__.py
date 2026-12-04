from fastapi import APIRouter

from components.src.router import (
    academic_router,
    attendance_router,
    auth_router,
    groups_router,
    people_router,
    schedules_router,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router.router)
api_router.include_router(people_router.router)
api_router.include_router(groups_router.router)
api_router.include_router(academic_router.router)
api_router.include_router(schedules_router.router)
api_router.include_router(attendance_router.router)
