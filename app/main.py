from contextlib import asynccontextmanager

from aiogram.types import Update
from fastapi import FastAPI, Request

from app.bot.bot_base import bot, dp
from app.bot.handlers.admin import admin_router
from app.bot.middleware.ScheduleMiddleware import ScheduleMiddleware
from app.data.redis.redis_client_manager import RedisClientManager
from app.data.redis.redis_schedule_storage import RedisScheduleStorage
from app.data.repository.ScheduleRepository import ScheduleRepository
from app.domain.services.schedule_service import ScheduleService
from app.log import logger
from app.routers import router
from app.settings import settings


@asynccontextmanager
async def lifespan(fast_app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("🚀 Starting CyberCollege API...")
    print(f"Redis URL: {settings.REDIS_URL}")
    print(f"Debug mode: {settings.DEBUG}")

    redis_manager = RedisClientManager(settings.REDIS_URL)
    await redis_manager.initialize()

    redis_schedule_storage = RedisScheduleStorage(redis_manager)
    schedule_repo = ScheduleRepository(redis_schedule_storage)

    dp.include_router(admin_router)
    dp.message.middleware(ScheduleMiddleware(schedule_repo))

    try:
        await redis_manager.initialize()

        await bot.set_webhook(
            url=settings.get_webhook_url(),
            allowed_updates=dp.resolve_used_update_types(),
            drop_pending_updates=True
        )
    except Exception as e:
        print(f"Failed to initialize services {e}")
        import traceback

        print(traceback.format_exc())
        raise

    yield {"redis_schedule_storage": redis_schedule_storage}

    # Shutdown
    print("Cleaning up services...")
    await redis_manager.close()
    await bot.delete_webhook()
    print("Services cleaned up")

app = FastAPI(
    title="CyberCollege API",
    lifespan=lifespan,
)

app.include_router(router, prefix="/api/v1")



@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {
        "message": "CyberCollege API",
        "version": "v1",
        "docs": "/docs",
        "health": "/health",
    }


@app.post('/webhook')
async def webhook(request: Request):
    logger.info('Получен запрос на вебхук')
    update = Update.model_validate(await request.json(), context={'bot': bot})
    await dp.feed_update(bot, update)
    logger.info('Обновление обработано')


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=settings.DEBUG)