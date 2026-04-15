from pydantic_settings import BaseSettings, SettingsConfigDict


class EmailSettings(BaseSettings):
    login: str = ""
    password: str = ""
    host: str = ""
    port: int = 587

    model_config = SettingsConfigDict(env_prefix="EMAIL_")


email_settings = EmailSettings()
