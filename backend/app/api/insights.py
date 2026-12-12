"""Insight endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request, Response

from app.api.common import finalize, meta
from app.db import queries

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("")
def list_insights(
    request: Request,
    response: Response,
    status: str | None = Query(None),
) -> dict:
    version = queries.data_version()
    data = queries.insights(status)
    return finalize(
        request,
        response,
        data,
        meta(version, n=len(data)),
    )


@router.get("/{insight_id}")
def get_insight(insight_id: str, request: Request, response: Response) -> dict:
    version = queries.data_version()
    data = queries.insight(insight_id)
    if data is None:
        raise HTTPException(status_code=404, detail=f"Unknown insight: {insight_id}")
    return finalize(request, response, data, meta(version, n=1))
