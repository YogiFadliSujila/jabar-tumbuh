"""Database engine factory (SQLAlchemy Core; schema is managed by migrations)."""

from __future__ import annotations

from functools import lru_cache

from sqlalchemy import Engine, create_engine

from app.core.config import get_settings


@lru_cache
def get_engine() -> Engine:
    """Create the process-wide engine; fail loudly when DATABASE_URL is absent."""
    settings = get_settings()
    if not settings.database_url:
        raise RuntimeError(
            "DATABASE_URL is not set. Create .env from .env.example and fill it, "
            "or export DATABASE_URL before running ingestion."
        )
    return create_engine(settings.database_url, pool_pre_ping=True)
