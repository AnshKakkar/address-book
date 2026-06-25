"""
Application configuration.

Centralizes all configurable settings using Pydantic's BaseSettings so
values can be overridden via environment variables or a `.env` file
without touching code.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment variables"""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # General
    app_name: str = "Address Book API"
    app_version: str = "1.0.0"
    api_v1_prefix: str = "/api/v1"

    # Database
    database_url: str = "sqlite:///./addressbook.db"

    # Logging
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance"""
    return Settings()
