from datetime import datetime, timedelta
from typing import List

from app.domain.core.model.model import DayBlock, ScheduleDate


def is_actual_date(day_blocks: List[DayBlock]):
    first_block = day_blocks[0].schedule_date
    file_start_date = datetime(
        first_block.year, first_block.month, first_block.day
    ).date()

    # Понедельник текущей недели
    today = datetime.now().date()
    current_week_monday = today - timedelta(days=today.weekday())

    # ПРОВЕРКА: файл должен начинаться не раньше текущего понедельника
    if file_start_date < current_week_monday:
        raise ValueError(
            f"Слишком старое расписание: {file_start_date} "
            f"(требуется с {current_week_monday})"
        )

    print(f"Валиден: начинается с {file_start_date}")


b = [
    DayBlock(schedule_date=ScheduleDate(year=2025, month=12, day=29), start_row=2, end_row=12),
    DayBlock(schedule_date=ScheduleDate(year=2025, month=12, day=30), start_row=12, end_row=22),
    DayBlock(schedule_date=ScheduleDate(year=2025, month=12, day=31), start_row=22, end_row=32),
    DayBlock(schedule_date=ScheduleDate(year=2026, month=1, day=1), start_row=32, end_row=42),
    DayBlock(schedule_date=ScheduleDate(year=2026, month=2, day=2), start_row=42, end_row=52)
]

b_old = [
    DayBlock(schedule_date=ScheduleDate(year=2025, month=12, day=22), start_row=2, end_row=12),
    DayBlock(schedule_date=ScheduleDate(year=2025, month=12, day=23), start_row=12, end_row=22),
    DayBlock(schedule_date=ScheduleDate(year=2025, month=12, day=24), start_row=22, end_row=32),
    DayBlock(schedule_date=ScheduleDate(year=2025, month=12, day=25), start_row=32, end_row=42),
    DayBlock(schedule_date=ScheduleDate(year=2025, month=12, day=26), start_row=42, end_row=52)
]

is_actual_date(b_old)