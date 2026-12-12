"""FastAPI application entrypoint."""

from fastapi import FastAPI

from app import __version__
from app.schemas.health import HealthResponse

app = FastAPI(
    title="Dashboard Insight Stunting & Gizi Jawa Barat",
    version=__version__,
    description="API dashboard insight stunting & gizi Provinsi Jawa Barat.",
)


@app.get("/health", response_model=HealthResponse, tags=["operasional"])
def health() -> HealthResponse:
    """Return a lightweight liveness signal without touching the database."""
    return HealthResponse(status="ok")
