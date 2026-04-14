from pydantic import field_validator
from pydantic_core.core_schema import ValidationInfo
from pydantic_settings import BaseSettings, SettingsConfigDict


class PostgresSettings(BaseSettings):
    HOST: str
    PORT: int
    USER: str
    PASSWORD: str
    NAME: str
    POOL_MIN_SIZE: int = 2
    POOL_MAX_SIZE: int = 10
    DATABASE_URI: str | None = None

    model_config = SettingsConfigDict(env_prefix="DB_")

    @field_validator("DATABASE_URI", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: str | None, values: ValidationInfo) -> str:
        if isinstance(v, str):
            return v

        return (
            f"postgresql+asyncpg://{values.data.get('USER')}:"
            f"{values.data.get('PASSWORD')}"
            f"@{values.data.get('HOST')}:{values.data.get('PORT')}"
            f"/{values.data.get('NAME')}"
        )
