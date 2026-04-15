from pydantic_settings import BaseSettings, SettingsConfigDict


class CelerySettings(BaseSettings):
    BROKER_URL: str = "redis://localhost:6379/0"
    RESULT_BACKEND: str = "redis://localhost:6379/0"

    model_config = SettingsConfigDict(env_prefix="CELERY_")
