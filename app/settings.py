import pathlib

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    REDIS_URL: str

    BASE_SITE: str
    BOT_TOKEN: str
    ADMIN_ID: str

    DEBUG: str = "DEBUG"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


    def get_webhook_url(self) -> str:
        """Возвращает URL вебхука с кодированием специальных символов."""
        return f"{self.BASE_SITE}/webhook"


settings = Settings()

