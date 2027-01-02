from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Read from environment variables, then from backend/.env. See .env.example."""

    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    # SecretStr keeps the password out of logs and error messages.
    database_url: SecretStr
    frontend_origin: str = "http://localhost:5173"
    session_days: int = Field(default=30, ge=1)
    session_cookie_secure: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
