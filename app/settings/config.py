from datetime import UTC, datetime

from pydantic_settings import BaseSettings, SettingsConfigDict



class Settings(BaseSettings):
    """This class contains all environment variables required"""

    PROJECT_NAME: str = "user-registration-api"
    VERSION: str = "0.0.1"
    START_API_DATE: datetime = datetime.now(UTC)

    model_config = SettingsConfigDict(extra="allow")

settings = Settings()  # type: ignore
