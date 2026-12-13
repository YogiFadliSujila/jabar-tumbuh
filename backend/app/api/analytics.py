"""Analytics endpoints for approved charts."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request, Response

from app.api.common import finalize, flags_counts, meta
from app.db import queries

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _validate_indicator(key: str) -> dict:
    indicator = queries.get_indicator(key)
    if indicator is None:
        raise HTTPException(status_code=404, detail=f"Unknown indicator: {key}")
    return indicator


@router.get("/inequality")
def inequality(
    request: Request,
    response: Response,
    indicator: str = "stunting_pct",
) -> dict:
    row = _validate_indicator(indicator)
    version = queries.data_version()
    data = queries.inequality(indicator)
    return finalize(
        request,
        response,
        data,
        meta(version, indicator=indicator, unit=row.get("unit"), n=sum(d["n"] for d in data)),
    )


@router.get("/burden-vs-rate")
def burden_vs_rate(
    request: Request,
    response: Response,
    year: int = Query(2024, ge=1900, le=2100),
) -> dict:
    version = queries.data_version()
    data = queries.burden_vs_rate(year)
    return finalize(
        request,
        response,
        data,
        meta(
            version,
            indicator="stunting_pct",
            unit="persen",
            year=year,
            n=len(data),
            flags=flags_counts(data),
        ),
    )


@router.get("/consistency/stunting")
def consistency(request: Request, response: Response) -> dict:
    version = queries.data_version()
    data = queries.consistency_stunting()
    return finalize(
        request,
        response,
        data,
        meta(version, indicator="stunting_pct", unit="poin persen", n=data["n"]),
    )


@router.get("/service-cascade")
def service_cascade(
    request: Request,
    response: Response,
    year: int = Query(2024, ge=1900, le=2100),
) -> dict:
    version = queries.data_version()
    data = queries.service_cascade(year)
    return finalize(
        request,
        response,
        data,
        meta(
            version,
            indicator="anc_visit_pct",
            unit="persen",
            year=year,
            n=len(data),
            flags=flags_counts(data),
        ),
    )


@router.get("/fe-coverage")
def fe_coverage(
    request: Request,
    response: Response,
    year: int = Query(2018, ge=1900, le=2100),
) -> dict:
    version = queries.data_version()
    data = queries.fe_coverage(year)
    return finalize(
        request,
        response,
        data,
        meta(
            version,
            indicator="tablet_fe_by_type",
            unit="persen",
            year=year,
            n=len(data),
            flags=flags_counts(data),
        ),
    )


@router.get("/series-breaks")
def series_breaks(request: Request, response: Response) -> dict:
    version = queries.data_version()
    data = queries.series_breaks()
    return finalize(
        request,
        response,
        data,
        meta(
            version,
            indicator="stunting_pct",
            unit="persen",
            n=data["n_events"],
            flags={"series_break": data["n_events"]},
        ),
    )


@router.get("/yearly-change")
def yearly_change(
    request: Request,
    response: Response,
    from_year: int = Query(2019, alias="from", ge=1900, le=2100),
    to_year: int = Query(2024, alias="to", ge=1900, le=2100),
) -> dict:
    if from_year >= to_year:
        raise HTTPException(status_code=422, detail="from harus < to")
    version = queries.data_version()
    data = queries.yearly_change(from_year, to_year)
    return finalize(
        request,
        response,
        data,
        meta(
            version,
            indicator="stunting_pct",
            unit="poin persen",
            year=to_year,
            n=len(data),
            flags=flags_counts(data),
        ),
    )
