import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    warehouse_enable_reset: bool = False
    warehouse_base_url: str = "http://127.0.0.1:8000"
    warehouse_database_url: str = "sqlite:///db/stocks.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

settings = Settings(
    _env_file=os.getenv("WAREHOUSE_ENV_FILE", ".env")
)
