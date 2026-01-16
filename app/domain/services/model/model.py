from typing import List

from pydantic import BaseModel


class ScheduleModel(BaseModel):
    group: str
    period: List[str]


class WeekScheduleModel(BaseModel):
    schedule: dict
    period: List[str]
