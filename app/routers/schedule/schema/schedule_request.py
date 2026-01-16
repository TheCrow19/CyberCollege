from typing import List

from pydantic import BaseModel


class ScheduleRequest(BaseModel):
    group: str
    period: List[str]