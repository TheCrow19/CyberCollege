from typing import List

from pydantic import BaseModel


class ScheduleDate(BaseModel):
    year: int
    month: int
    day: int

class DayBlock(BaseModel):
    schedule_date: ScheduleDate
    start_row: int
    end_row: int
