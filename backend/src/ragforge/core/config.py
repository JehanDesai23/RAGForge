import os
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

PROJECT_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    postgres_db: str = os.getenv("POSTGRES_DB", "ragforge")
    postgres_user: str = os.getenv("POSTGRES_USER", "ragforge")
    postgres_password: SecretStr
    postgres_host: str = os.getenv("POSTGRES_HOST", "localhost")
    postgres_port: int = int(os.getenv("POSTGRES_PORT", "5432"))

    pool_size: int = int(os.getenv("POOL_SIZE", "5"))
    max_overflow: int = int(os.getenv("MAX_OVERFLOW", "5"))
    pool_timeout: int = int(os.getenv("POOL_TIMEOUT", "30"))

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+asyncpg",
            host=self.postgres_host,
            port=self.postgres_port,
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            database=self.postgres_db,
        )


settings = Settings()
