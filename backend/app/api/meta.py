"""Metadata endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request, Response

from app.api.common import finalize, meta
from app.db import queries

router = APIRouter(prefix="/meta", tags=["metadata"])


@router.get("/datasets")
def datasets(request: Request, response: Response) -> dict:
    version = queries.data_version()
    data = queries.list_datasets()
    payload_meta = meta(
        version,
        n=len(data),
        flags={},
    )
    return finalize(request, response, data, payload_meta)


@router.get("/derived")
def derived(request: Request, response: Response) -> dict:
    version = queries.data_version()
    data = queries.list_derived_indicators()
    return finalize(request, response, data, meta(version, n=len(data)))


@router.get("/regions")
def regions(request: Request, response: Response) -> dict:
    version = queries.data_version()
    data = queries.list_regions()
    return finalize(request, response, data, meta(version, n=len(data)))


@router.get("/years")
def years(
    request: Request,
    response: Response,
    indicator: str = Query(..., min_length=1),
) -> dict:
    if queries.get_indicator(indicator) is None:
        raise HTTPException(status_code=404, detail=f"Unknown indicator: {indicator}")
    version = queries.data_version()
    data = queries.list_years(indicator)
    return finalize(
        request,
        response,
        data,
        meta(version, indicator=indicator, n=len(data)),
    )


@router.get("/last-sync")
def last_sync(request: Request, response: Response) -> dict:
    version = queries.data_version()
    data = queries.last_sync()
    return finalize(request, response, data, meta(version))
