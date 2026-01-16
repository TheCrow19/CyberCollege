from typing import List

from pydantic import BaseModel


class ScheduleDataModel(BaseModel):
    group: str
    period: List[str]

class WeekScheduleDataModel(BaseModel):
    schedule: dict
    period: List[str]