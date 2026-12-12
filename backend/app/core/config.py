"""Application configuration."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings read from environment variables (and a local .env if present)."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    galura_base_url: str = "https://galura.jabarprov.go.id/api/bigdata"
    galura_timeout_seconds: float = 30.0
    galura_per_page: int = 100
    galura_max_retries: int = 3
    galura_min_interval_seconds: float = 0.5
    galura_retry_backoff_seconds: float = 1.0
    galura_retry_backoff_max_seconds: float = 8.0


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings instance."""
    return Settings()
