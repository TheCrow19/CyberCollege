from fastapi import Request

from app.data.repository.ScheduleRepository import ScheduleRepository
from app.domain.services.schedule_service import ScheduleService


async def get_schedule_repository(request: Request) -> ScheduleRepository:
    return ScheduleRepository(request.state.redis_schedule_storage)

async def get_schedule_service(request: Request) -> ScheduleService:
    repo = await get_schedule_repository(request)
    return ScheduleService(schedule_repository=repo)