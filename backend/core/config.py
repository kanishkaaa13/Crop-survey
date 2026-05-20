from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="AgroVision Backend", alias="APP_NAME")
    debug: bool = Field(default=True, alias="DEBUG")

    database_url: str = Field(..., alias="DATABASE_URL")
    jwt_algorithm: str = Field(default="RS256", alias="JWT_ALGORITHM")
    jwt_private_key: str = Field(..., alias="JWT_PRIVATE_KEY")
    jwt_public_key: str = Field(..., alias="JWT_PUBLIC_KEY")

    access_token_expire_minutes: int = Field(default=15, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, alias="REFRESH_TOKEN_EXPIRE_DAYS")
    refresh_token_cookie_name: str = Field(default="agrovision_refresh_token", alias="REFRESH_TOKEN_COOKIE_NAME")
    refresh_token_cookie_secure: bool = Field(default=False, alias="REFRESH_TOKEN_COOKIE_SECURE")
    refresh_token_cookie_samesite: str = Field(default="lax", alias="REFRESH_TOKEN_COOKIE_SAMESITE")

    @property
    def refresh_token_expire_seconds(self) -> int:
        return self.refresh_token_expire_days * 24 * 60 * 60


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
