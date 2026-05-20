from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    environment: str = Field(default="development", alias="AGROVISION_ENV")
    debug: bool = Field(default=True, alias="AGROVISION_DEBUG")
    app_name: str = Field(default="AgroVision API", alias="BACKEND_APP_NAME")
    api_prefix: str = Field(default="/api/v1", alias="BACKEND_API_PREFIX")
    cors_origins_raw: str = Field(default="http://localhost:3000", alias="BACKEND_CORS_ORIGINS")
    secret_key: str = Field(alias="BACKEND_SECRET_KEY")
    access_token_expire_minutes: int = Field(default=30, alias="BACKEND_ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=14, alias="BACKEND_REFRESH_TOKEN_EXPIRE_DAYS")
    database_url: str = Field(alias="BACKEND_DATABASE_URL")
    sync_database_url: str = Field(alias="BACKEND_SYNC_DATABASE_URL")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="BACKEND_REDIS_URL")
    openweather_api_key: str | None = Field(default=None, alias="BACKEND_OPENWEATHER_API_KEY")
    openai_api_key: str | None = Field(default=None, alias="BACKEND_OPENAI_API_KEY")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins_raw.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
