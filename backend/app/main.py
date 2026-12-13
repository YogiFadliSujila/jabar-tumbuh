"""FastAPI application entrypoint."""

from __future__ import annotations

import logging
from datetime import UTC, datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app import __version__
from app.api import admin, analytics, indicators, insights, meta, quality
from app.core.config import get_settings
from app.schemas.health import HealthResponse

logger = logging.getLogger(__name__)
settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit])

app = FastAPI(
    title="Dashboard Insight Stunting & Gizi Jawa Barat",
    version=__version__,
    description="API dashboard insight stunting & gizi Provinsi Jawa Barat.",
)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip() for origin in settings.cors_allow_origins.split(",") if origin.strip()
    ],
    allow_origin_regex=settings.cors_allow_origin_regex or None,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

for router in (
    meta.router,
    indicators.router,
    analytics.router,
    insights.router,
    quality.router,
    admin.router,
):
    app.include_router(router, prefix="/api/v1")


def _error(status: int, code: str, message: str, details: dict | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or {},
            }
        },
    )


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
    if isinstance(exc.detail, dict):
        message = str(exc.detail.get("message", exc.detail))
        details = dict(exc.detail)
    else:
        message = str(exc.detail)
        details = {}
    return _error(exc.status_code, "http_error", message, details)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    return _error(
        422,
        "invalid_param",
        "Parameter tidak valid",
        {"errors": jsonable_encoder(exc.errors())},
    )


@app.exception_handler(RateLimitExceeded)
async def rate_limit_error(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    return _error(429, "rate_limited", "Terlalu banyak permintaan", {})


@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled API error on %s", request.url.path)
    return _error(500, "internal_error", "Terjadi kesalahan internal", {})


@app.get("/health", response_model=HealthResponse, tags=["operasional"])
def health() -> HealthResponse:
    """Return a lightweight liveness signal without touching the database."""
    return HealthResponse(status="ok")


@app.get("/", tags=["operasional"])
def root() -> dict:
    return {
        "name": "Dashboard Insight Stunting & Gizi Jawa Barat",
        "version": __version__,
        "docs": "/docs",
        "computed_at": datetime.now(UTC).isoformat(),
    }
