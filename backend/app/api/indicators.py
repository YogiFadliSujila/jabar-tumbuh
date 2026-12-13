"""Indicator endpoints."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Request, Response

from app.api.common import finalize, flags_counts, meta
from app.db import queries

router = APIRouter(tags=["indicators"])


def _indicator(key: str) -> dict:
    indicator = queries.get_indicator(key)
    if indicator is None:
        raise HTTPException(status_code=404, detail=f"Unknown indicator: {key}")
    return indicator


@router.get("/observations")
def observations(
    request: Request,
    response: Response,
    indicator: str = Query(..., min_length=1),
    year: int | None = None,
    region: int | None = None,
    category: str | None = None,
    include_flagged: bool = False,
    page: int = Query(1, ge=1),
    per_page: int = Query(100, ge=1, le=500),
) -> dict:
    indicator_meta = _indicator(indicator)
    if indicator_meta.get("kind") == "derived":
        raise HTTPException(
            status_code=422,
            detail=(
                "Endpoint observations hanya untuk dataset mentah; "
                "gunakan summary/trend/map untuk indikator turunan."
            ),
        )
    version = queries.data_version()
    result = queries.observations(
        indicator,
        year=year,
        region=region,
        category=category,
        include_flagged=include_flagged,
        page=page,
        per_page=per_page,
    )
    return finalize(
        request,
        response,
        result["rows"],
        meta(
            version,
            indicator=indicator,
            unit=indicator_meta.get("unit"),
            year=year,
            n=result["total"],
            flags=flags_counts(result["rows"]),
            pagination={
                "page": result["page"],
                "per_page": result["per_page"],
                "total": result["total"],
            },
        ),
    )


@router.get("/indicators/{key}/summary")
def summary(
    key: str,
    request: Request,
    response: Response,
    year: int | None = None,
    category: str | None = None,
) -> dict:
    indicator = _indicator(key)
    version = queries.data_version()
    data = queries.summary(key, year=year, category=category)
    return finalize(
        request,
        response,
        data,
        meta(
            version,
            indicator=key,
            unit=indicator.get("unit"),
            year=year,
            n=data.get("n"),
            flags=data.get("flags", {}),
        ),
    )


@router.get("/indicators/{key}/trend")
def trend(
    key: str,
    request: Request,
    response: Response,
    region: int | None = None,
    category: str | None = None,
    agg: Literal["median", "weighted"] = "median",
) -> dict:
    indicator = _indicator(key)
    version = queries.data_version()
    if agg == "weighted":
        if key != "stunting_pct" or indicator.get("kind") != "raw":
            raise HTTPException(
                status_code=422,
                detail="agg=weighted hanya tersedia untuk stunting_pct",
            )
        data = queries.weighted_stunting_trend(region=region)
    else:
        data = queries.trend(key, region=region, category=category)
    flag_counts: dict[str, int] = {}
    for item in data:
        for flag, count in (item.get("flags") or {}).items():
            flag_counts[flag] = flag_counts.get(flag, 0) + int(count)
    return finalize(
        request,
        response,
        data,
        meta(
            version,
            indicator=key,
            unit=indicator.get("unit"),
            n=sum(item.get("n", 0) for item in data),
            flags=flag_counts,
        ),
    )


@router.get("/indicators/{key}/map")
def map_values(
    key: str,
    request: Request,
    response: Response,
    year: int = Query(..., ge=1900, le=2100),
    category: str | None = None,
) -> dict:
    indicator = _indicator(key)
    version = queries.data_version()
    data = queries.map_values(key, year, category=category)
    return finalize(
        request,
        response,
        data,
        meta(
            version,
            indicator=key,
            unit=indicator.get("unit"),
            year=year,
            n=sum(1 for row in data if row.get("usable", row.get("value") is not None)),
            flags=flags_counts(data),
        ),
    )
