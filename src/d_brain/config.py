"""Конфигурация приложения с использованием Pydantic Settings."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения, загружаемые из переменных окружения."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    telegram_bot_token: str = Field(description="Токен Telegram Bot API")
    deepgram_api_key: str = Field(default="", description="API-ключ Deepgram для транскрипции (опционально)")
    vault_path: Path = Field(
        default=Path("./vault"),
        description="Путь к директории Obsidian vault",
    )
    allowed_user_ids: list[int] = Field(
        default_factory=list,
        description="Список ID пользователей Telegram с доступом к боту",
    )
    allow_all_users: bool = Field(
        default=False,
        description="Разрешить доступ всем пользователям (риск безопасности!)",
    )

    @property
    def daily_path(self) -> Path:
        """Путь к директории ежедневных заметок."""
        return self.vault_path / "daily"

    @property
    def attachments_path(self) -> Path:
        """Путь к директории вложений."""
        return self.vault_path / "attachments"

    @property
    def thoughts_path(self) -> Path:
        """Путь к директории мыслей."""
        return self.vault_path / "thoughts"


def get_settings() -> Settings:
    """Получить экземпляр настроек приложения."""
    return Settings()
