from enum import Enum

import orjson

from app.data.redis.redis_client_manager import RedisClientManager
from app.data.repository.model.model import ScheduleDataModel, WeekScheduleDataModel
from app.log import logger


class RedisKeys(Enum):
    schedule = "schedule"
    groups = "groups"
    days = "days"


class RedisScheduleStorage:
    def __init__(self, redis: RedisClientManager):
        self._redis_manager: RedisClientManager = redis
        self._redis = self._redis_manager.redis
        self.ttl = 1000

    @staticmethod
    def _generate_key(key: RedisKeys, *values: str) -> str:
        match key:
            case RedisKeys.schedule:
                return "schedule:" + ":".join(values)
            case RedisKeys.groups:
                return "schedule:groups"
            case RedisKeys.days:
                return "schedule:days:" + ":".join(values)

    async def group_exists(self, group: str) -> bool:
        return True if await self._redis.sismember(self._generate_key(RedisKeys.groups), group) == 1 else False

    async def get_week_schedule(self, model: ScheduleDataModel) -> WeekScheduleDataModel:
        """
        :model
        group: "В-241"
        period: [
            "2025-12-08",
            "2025-12-09",
            "2025-12-10",
            "2025-12-11",
            "2025-12-12"
        ]
        :return: {'2025-12-08': [lessons...] }
        """
        async with self._redis.pipeline() as pipe:
            for day in model.period:
                schedule_key = self._generate_key(RedisKeys.schedule, model.group, day)
                await pipe.get(schedule_key)

            raw_results = await pipe.execute()

        result: dict[str, list] = {}
        for day, raw in zip(model.period, raw_results):
            if raw is None:
                logger.warning(f"Missing schedule for {model.group} {day}")
                result[day] = []
                continue

            result[day] = orjson.loads(raw)

        return WeekScheduleDataModel(
            schedule=result,
            period=model.period,
        )

    async def save_schedule(self, schedule: dict):
        """
        :param schedule:
            {
              "Д-151": {
                "2025-12-08": [lessons...],
                "2025-12-09": [lessons...],
                "2025-12-10": [lessons...]
              }
            }

        keys:
            schedule key: schedule:ЮР-241:2025-12-12 -> [lessons...]
            groups key: schedule:groups -> {ЮР-243, ЮР-242, ....}
            days key: schedule:days:ЮР-241 -> {2025-11-12, 2025-12-12, ...}

        :return:
        """
        async with self._redis.pipeline() as pipe:
            for group, schedule_val in schedule.items():
                for date, lessons in schedule_val.items():
                    schedule_key = self._generate_key(RedisKeys.schedule, group, date)
                    days_key = self._generate_key(RedisKeys.days, group)

                    value = orjson.dumps(lessons)

                    await pipe.set(schedule_key, value)
                    await pipe.sadd(days_key, date)

                groups_key = self._generate_key(RedisKeys.groups)
                await pipe.sadd(groups_key, group)

            await pipe.execute()

