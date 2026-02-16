"""Application configuration."""
from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    app_name: str = "Smart Health Assistant"
    debug: bool = False
    # Auth
    secret_key: str = "change-me-in-production-use-env"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7  # 7 days
    # Database
    database_url: str = "sqlite+aiosqlite:///./health_assistant.db"
    # Redis (optional)
    redis_url: str | None = None
    # ML
    model_path: str = "ml_models"
    symptom_dataset_path: str = "data/symptom_condition_data.csv"
    # Limits
    max_symptom_text_length: int = 500
    min_symptom_text_length: int = 5
    max_audio_seconds: int = 20
    # Storage
    export_storage_path: str = "exports"
    # i18n
    default_language: str = "en"
    supported_languages: list[str] = ["en", "ur"]

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
