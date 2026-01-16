from fastapi import APIRouter

from app.routers.schedule.schedule import schedule_router

router = APIRouter()

router.include_router(schedule_router, prefix="/schedule", tags=["schedule"])