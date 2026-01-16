import asyncio

from aiogram import Router, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart
from aiogram.types import Message
from fastapi import Depends

from app.bot.bot_base import bot
from app.di.get_schedule_service import get_schedule_service
from app.domain.services.schedule_service import ScheduleService
from app.log import logger
from files.dir import files_dir

admin_router = Router()

@admin_router.message(CommandStart())
async def command_start(message: Message):
    await message.answer("Салют!")


@admin_router.message(F.document)
async def message_simple(
        message: Message,
        schedule_service: ScheduleService
):
    if message.document.mime_type != "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
        return

    if message.document.file_size and message.document.file_size > 20 * 1024 * 1024:
        logger.warning(f"Файл > 20MB: {message.document.file_name}")
        return

    file = await bot.get_file(message.document.file_id)
    file_name = message.document.file_name

    files_dir.mkdir(parents=True, exist_ok=True)
    destination = files_dir / file_name

    try:
        await message.bot.download(file, destination=destination)
        logger.info(f"Файл расписания скачан: {destination}")

        await schedule_service.validate_file(file_name)
    except TelegramBadRequest as e:
        logger.error(f"Telegram ошибка: {e}")
    except asyncio.TimeoutError:
        logger.error("Таймаут скачивания")
    except Exception as e:
        logger.error(f"Неожиданная ошибка: {e}")