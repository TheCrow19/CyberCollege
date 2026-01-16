from fastapi import Depends

from fastapi import APIRouter

from app.di.get_schedule_service import get_schedule_service
from app.domain.services.model.model import ScheduleModel
from app.domain.services.schedule_service import ScheduleService
from app.routers.schedule.schema.schedule_request import ScheduleRequest
from app.routers.schedule.schema.schedule_response import ScheduleResponse

schedule_router = APIRouter()


@schedule_router.get("/", tags=["schedule"])
async def get_week_schedule(
        request: ScheduleRequest,
        schedule_service: ScheduleService = Depends(get_schedule_service)
):
    group_exists = await schedule_service.group_exists(request.group)
    if not group_exists:
        return {}

    schedule = await schedule_service.get_group_week_schedule(
        ScheduleModel(
            group=request.group,
            period=request.period,
        )
    )

    return ScheduleResponse(
        schedule=schedule.schedule,
        period=schedule.period,
    )