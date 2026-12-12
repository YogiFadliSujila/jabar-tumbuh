"""Data-quality endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Request, Response

from app.api.common import finalize, meta
from app.db import queries

router = APIRouter(tags=["quality"])


@router.get("/data-quality")
def data_quality(request: Request, response: Response) -> dict:
    version = queries.data_version()
    data = queries.quality_summary()
    return finalize(request, response, data, meta(version, n=len(data)))
