from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import Message

from app.data.repository.ScheduleRepository import ScheduleRepository
from app.domain.services.schedule_service import ScheduleService


class ScheduleMiddleware(BaseMiddleware):
    def __init__(self, schedule_repo: ScheduleRepository):
        self.schedule_repo = schedule_repo

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ):
        data["schedule_service"] = ScheduleService(self.schedule_repo)
        return await handler(event, data)
