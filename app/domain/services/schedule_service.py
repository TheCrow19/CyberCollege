from app.domain.core.schedule_parser import ScheduleReader
from app.domain.core.utils.groups import groups
from app.data.repository.ScheduleRepository import ScheduleRepository
from app.domain.services.model.model import ScheduleModel, WeekScheduleModel
from app.log import logger


class ScheduleService:
    def __init__(self, schedule_repository: ScheduleRepository):
        self._repo = schedule_repository

    async def validate_file(self, file_name: str):
        """
        Проверить файл:
         - Расписание или нет
         - Есть ли такое уже расписание
        :param file_name:
        :return:
        """
        reader = ScheduleReader(file_name)

        try:
            day_blocks = reader.validate_file()
            if not day_blocks:
                raise ValueError("Файл не содержит расписания")

            start, end = day_blocks[0], day_blocks[-1]
        except ValueError as e:
            logger.error(e)

        except Exception as e:
            logger.error(f"При проверки файла расписания [{file_name}] произошла неизвестная ошибка: {e}")

    async def group_exists(self, group: str) -> bool:
        return await self._repo.group_exists(group)

    async def get_group_week_schedule(self, model: ScheduleModel) -> WeekScheduleModel:
        return await self._repo.get_week_schedule(model)

    async def upsert_week_schedule(self):
        file_name = "8-12_Dekabrya_2_Kurs.xlsx"
        parser = ScheduleReader(groups, file_name)
        schedule = parser.execute()

        await self._repo.save_schedule(schedule)
