import re
from datetime import date
from enum import Enum
from typing import List

import pandas as pd

from app.domain.core.model.model import DayBlock, ScheduleDate
from app.domain.core.utils.groups import groups
from app.domain.core.utils.re_patterns import DATE_RE, TEACHER_PATTERN, TIME_PATTERN, SUBGROUP_PATTERN, DISTANT_PATTERN
from app.domain.core.utils.word_roots import MONTHS_ROOTS, DAY_ROOTS
from files.dir import files_dir


class SchedulePartType(Enum):
    teacher = 0
    subgroup = 1
    time = 2
    distant = 3


class ScheduleReader:
    def __init__(self, file_name: str, schedule: dict = None):
        self.file_name = file_name
        self.schedule = schedule

    def validate_file(self) -> List[DayBlock]:
        df = self._read_schedule()
        df = self._delete_numeric_row(df)

        day_blocks = self._find_day_blocks(df)
        return day_blocks

    def execute(self) -> dict:
        df = self._read_schedule()
        df = self._delete_numeric_row(df)

        day_blocks = self._find_day_blocks(df)
        schedule = self._build_schedule(df, day_blocks)
        return schedule

    def _read_schedule(self) -> pd.DataFrame:
        """
        Читает полученный файл.
        :return:
        """
        dirs = files_dir / self.file_name
        return pd.read_excel(dirs, header=None)

    def _find_day_blocks(self, df: pd.DataFrame) -> List[DayBlock]:
        """
        Ищем строки, где в первой колонке встречается название дня недели.
        """
        day_rows = []

        for idx, val in df[0].items():
            if not isinstance(val, str):
                continue

            matched = self._get_days_week(val)
            if matched:
                _, date_str = val.split(",")
                day_rows.append((date_str.strip(), idx))

        blocks = []
        for i in range(len(day_rows)):
            date_str, start = day_rows[i]
            end = day_rows[i + 1][1] if i + 1 < len(day_rows) else len(df)

            blocks.append(
                DayBlock(
                    schedule_date=self._parse_date(date_str),
                    start_row=start,
                    end_row=end
                )
            )

        return blocks

    def _parse_date(self, date_str: str) -> ScheduleDate:
        """

        :param date_str:
        :return:
        """
        year = 2025

        m = re.search(DATE_RE, date_str)
        if not m:
            raise ValueError(f"Не удалось извлечь дату из строки: {date_str}")

        day = int(m.group(1))
        month_word = m.group(2)
        month = self._get_month_number(month_word)

        if not month:
            raise ValueError(f"Не удалось определить месяц из слова: {month_word}")

        return ScheduleDate(
            year=year,
            month=month,
            day=day,
        )

    @staticmethod
    def _match_by_root(word: str, mapping: dict) -> str | int | None:
        w = word.lower()
        for root, value in mapping.items():
            if root in w:
                return value
        return None

    def _get_month_number(self, month_word: str) -> int:
        return self._match_by_root(month_word, MONTHS_ROOTS)

    def _get_days_week(self, day: str) -> str:
        return self._match_by_root(day, DAY_ROOTS)

    @staticmethod
    def _delete_numeric_row(df: pd.DataFrame) -> pd.DataFrame:
        number_row = df.iloc[3].dropna()
        is_numeric = pd.to_numeric(number_row, errors="coerce").notna()
        if is_numeric.all():
            df = df.drop(df.index[3]).reset_index(drop=True)
        return df

    def _build_schedule(self, df: pd.DataFrame, blocks: List[DayBlock]) -> dict:
        """
        Составляет расписание для каждой группы и добавляет в общий массив.

        Пример:
        {
          "Д-151": {
            "2025-12-08": [lessons...],
            "2025-12-09": [lessons...],
            "2025-12-10": [lessons...]
          }
        }
        :param df:
        :param blocks:
        :return:
        """
        schedule = self.schedule

        for model in blocks:
            day_block: pd.DataFrame = df.iloc[model.start_row:model.end_row].reset_index(drop=True)
            day = day_block.iloc[:, 3:-3]

            date_key = date(
                model.schedule_date.year,
                model.schedule_date.month,
                model.schedule_date.day
            ).strftime("%Y-%m-%d")

            columns = list(day.items())
            for i in range(0, len(columns), 2):
                group_col = columns[i][1].fillna("-")
                room_col = columns[i + 1][1].fillna("-")

                group = group_col.iloc[0]
                df_pair = pd.concat([group_col, room_col], axis=1).iloc[1:].copy()
                df_pair.index = range(1, len(df_pair) + 1)

                study_day = []

                for idx, row_series in df_pair.iterrows():
                    row = row_series.to_list()

                    if all(str(x).strip() in ("", "-") for x in row):
                        continue

                    lesson = self._extract_schedule_row(row)
                    study_day.append({"idx": idx, **lesson})

                schedule.setdefault(group, {})[date_key] = study_day

        return schedule

    def _extract_schedule_row(self, items: List[str]):
        """

        :param items:
        :return:
        """
        raw_lecture, raw_room = items

        # Инициализация результата
        result = {
            "subject": None,
            "teacher": None,
            "room": None,
            "time": None,
            "subgroup": None,
        }

        # Разделяем строки по переносам
        lines = self._safe_str(raw_lecture).split("\n")
        processed_parts = set()

        for line in lines:
            parsed = self.parse_lesson_part(line)
            if not parsed:
                continue

            value, type_str = parsed
            processed_parts.add(line)

            if type_str == SchedulePartType.teacher:
                result["teacher"] = value
            elif type_str == SchedulePartType.subgroup:
                result["subgroup"] = value
            elif type_str == SchedulePartType.time:
                result["time"] = value

        # Оставшиеся строки считаем предметом
        subjects = [s.strip() for s in lines if s not in processed_parts]
        if subjects:
            result["subject"] = " ".join(subjects)

        # Обработка аудитории
        result["room"] = self._parse_room(raw_room)

        return result

    @staticmethod
    def parse_lesson_part(lesson: str):
        """
        Определяет, что за часть урока (teacher, time, subgroup)
        :param lesson:
        :return:
        """
        for pattern, type_str in [
            (TEACHER_PATTERN, SchedulePartType.teacher),
            (TIME_PATTERN, SchedulePartType.time),
            (SUBGROUP_PATTERN, SchedulePartType.subgroup),
        ]:
            match = re.search(pattern, lesson)
            if match:
                return match.group(0), type_str
        return None

    @staticmethod
    def _parse_room(room_str: str) -> str:
        """
        Приводит аудиторию к нужному виду, включая 'Дистант'
        :param room_str:
        :return:
        """
        room = str(room_str).strip()
        if room == "-" or room.isdigit():
            return room

        if re.search(DISTANT_PATTERN, room, flags=re.IGNORECASE):
            return "Дистант"

        return room

    @staticmethod
    def _safe_str(value) -> str:
        if isinstance(value, str):
            return value.strip()
        if value is None or (isinstance(value, float) and pd.isna(value)):
            return ""
        return str(value)



file_1 = "/files/1-5_Dekabrya_2_Kurs.xlsx"
file_2 = "/files/Subbota_6_Dekabrya.xlsx"
file_3 = "/files/8-12_Dekabrya_2_Kurs.xlsx"
file_4 = "/files/Subbota_13_Dekabrya.xlsx"


# parser = ScheduleReader(groups, file_3)
# parser.execute()


