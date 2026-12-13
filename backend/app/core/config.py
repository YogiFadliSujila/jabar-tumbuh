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
    sync_enabled: bool = False
    database_url: str | None = None
    cache_backend: str = "memory"
    redis_url: str | None = None
    cache_ttl_seconds: int = 86400
    http_cache_max_age_seconds: int = 60
    data_version_ttl_seconds: int = 30
    cors_allow_origins: str = "http://localhost:5173"
    cors_allow_origin_regex: str | None = (
        r"^https://jabar-tumbuh-[a-z0-9-]+-yogis-projects-b1fa4244\.vercel\.app$"
    )
    admin_token: str | None = None
    rate_limit: str = "120/minute"
    galura_base_url: str = "https://galura.jabarprov.go.id/api/bigdata"
    galura_timeout_seconds: float = 30.0
    galura_per_page: int = 100
    galura_max_retries: int = 3
    galura_min_interval_seconds: float = 0.5
    galura_retry_backoff_seconds: float = 1.0
    galura_retry_backoff_max_seconds: float = 8.0
    # Quality flags (ADR-009/010): screening thresholds, not clinical limits.
    over_100_estimate_max_pct: float = 200.0
    bad_denominator_min_ratio: float = 0.01
    bad_denominator_min_balita_ditimbang: int = 1000
    denominator_volatility_min_ratio: float = 0.30
    denominator_volatility_max_ratio: float = 4.0
    # Diagnostic only: a sharp reported-value change while the denominator is
    # stable (within +/-10%) is marked series_break; the value is not dropped.
    series_break_change_min: float = 0.50
    series_break_denominator_change_max: float = 0.10
    bootstrap_reps: int = 1000
    bootstrap_seed: int = 20261213
    weighted_base_year: int = 2019
    ceiling_auto_min_regions: int = 20
    ceiling_auto_share: float = 0.9


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings instance."""
    return Settings()
