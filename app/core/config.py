"""Настройки приложения, загружаемые из переменных окружения."""
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Конфигурация проекта через Pydantic Settings."""

    app_title: str = 'Благотворительный фонд поддержки котиков QRKot'
    description: str = 'Сервис для поддержки котиков'
    database_url: Optional[str] = None
    model_config = SettingsConfigDict(env_file='.env')


settings = Settings()
