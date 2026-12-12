"""Administrative endpoints (sync is intentionally not executed in the API)."""

from __future__ import annotations

from fastapi import APIRouter, Header, HTTPException, Query

from app.core.config import get_settings

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/sync")
def sync(
    dataset: str = Query("all"),
    x_admin_token: str | None = Header(default=None, alias="X-Admin-Token"),
) -> dict:
    """Refuse sync from the API; run ``make sync`` locally/CI instead (ADR-008)."""
    settings = get_settings()
    if not settings.sync_enabled or settings.app_env == "production":
        raise HTTPException(
            status_code=403,
            detail="Sync endpoint disabled. Run `make sync` locally/CI (ADR-008).",
        )
    if not settings.admin_token or x_admin_token != settings.admin_token:
        raise HTTPException(status_code=401, detail="Invalid admin token")
    raise HTTPException(
        status_code=501,
        detail=(
            "API never fetches Galura. Run `python -m app.ingestion.run "
            f"--dataset {dataset}` on the local/CI sync runner."
        ),
    )
