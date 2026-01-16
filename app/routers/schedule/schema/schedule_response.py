from typing import List

from pydantic import BaseModel


class ScheduleResponse(BaseModel):
    schedule: dict
    period: List[str]
