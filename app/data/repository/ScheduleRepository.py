from app.data.mappers.mappers import schedule_model_to_data_model, week_schedule_model_to_domain_model
from app.data.redis.redis_schedule_storage import RedisScheduleStorage
from app.domain.services.model.model import ScheduleModel, WeekScheduleModel


class ScheduleRepository:
    def __init__(self, storage: RedisScheduleStorage):
        self._storage = storage

    async def group_exists(self, group: str) -> bool:
        return await self._storage.group_exists(group)

    async def get_week_schedule(self, model: ScheduleModel) -> WeekScheduleModel:
        result = await self._storage.get_week_schedule(
            schedule_model_to_data_model(model)
        )

        return week_schedule_model_to_domain_model(result)

    async def save_schedule(self, schedule: dict):
        await self._storage.save_schedule(schedule)
