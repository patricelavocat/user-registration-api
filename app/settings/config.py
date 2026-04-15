from datetime import UTC, datetime

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.settings.celery import CelerySettings
from app.settings.psql import PostgresSettings


class Settings(BaseSettings):
    """This class contains all environment variables required"""

    PROJECT_NAME: str = "user-registration-api"
    VERSION: str = "0.0.1"
    START_API_DATE: datetime = datetime.now(UTC)
    POSTGRES: PostgresSettings = PostgresSettings()  # type: ignore
    EXTERNAL_URL: str = "https://localhost:8000"
    MOCK_EMAIL: bool = True
    CELERY: CelerySettings = CelerySettings()  # type: ignore

    model_config = SettingsConfigDict(extra="allow", env_file=".env")


settings = Settings()  # type: ignore
