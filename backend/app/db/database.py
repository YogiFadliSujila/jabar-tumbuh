"""Database engine factory (SQLAlchemy Core; schema is managed by migrations)."""

from __future__ import annotations

from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import make_url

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
    connect_args: dict[str, object] = {}
    # Supabase transaction pooler (port 6543) does not support prepared
    # statements across clients. ``None`` disables psycopg preparation;
    # ``0`` would prepare on the first execution.
    if make_url(settings.database_url).port == 6543:
        connect_args["prepare_threshold"] = None
    return create_engine(
        settings.database_url,
        pool_pre_ping=True,
        connect_args=connect_args,
    )
