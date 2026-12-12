"""Shared API helpers: envelopes, caching, flags."""

from __future__ import annotations

import copy
import hashlib
import json
import logging
from datetime import UTC, datetime
from typing import Any

from fastapi import Request, Response

from app.cache import get_cache
from app.core.config import get_settings

logger = logging.getLogger(__name__)
SOURCE = "Galura Jabar (Pemerintah Provinsi Jawa Barat)"


def cache_key(request: Request, data_version: int) -> str:
    query = "&".join(f"{key}={value}" for key, value in sorted(request.query_params.multi_items()))
    return f"v1:{request.url.path}?{query}:{data_version}"


def cached(request: Request, data_version: int) -> tuple[str, dict[str, Any] | None]:
    key = cache_key(request, data_version)
    return key, get_cache().get(key)


def store(key: str, payload: dict[str, Any]) -> None:
    get_cache().set(key, payload, get_settings().cache_ttl_seconds)


def hit_payload(cached_payload: dict[str, Any]) -> dict[str, Any]:
    payload = copy.deepcopy(cached_payload)
    payload["meta"]["cache"] = {"hit": True}
    return payload


def set_cache_headers(response: Response, *, hit: bool) -> None:
    response.headers["X-Cache"] = "HIT" if hit else "MISS"
    response.headers["Cache-Control"] = (
        f"public, max-age={get_settings().http_cache_max_age_seconds}"
    )


def etag(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def meta(
    data_version: int,
    *,
    indicator: str | None = None,
    unit: str | None = None,
    year: int | None = None,
    n: int | None = None,
    flags: dict[str, int] | None = None,
    pagination: dict[str, int] | None = None,
) -> dict[str, Any]:
    return {
        "indicator": indicator,
        "unit": unit,
        "year": year,
        "n": n,
        "flags": flags or {},
        "source": SOURCE,
        "data_version": data_version,
        "computed_at": datetime.now(UTC).isoformat(),
        "cache": {"hit": False},
        "pagination": pagination,
    }


def finalize(
    request: Request,
    response: Response,
    data: Any,
    meta_payload: dict[str, Any],
) -> dict[str, Any]:
    data_version = int(meta_payload["data_version"])
    key, cached_payload = cached(request, data_version)
    if cached_payload is not None:
        set_cache_headers(response, hit=True)
        payload = hit_payload(cached_payload)
        response.headers["ETag"] = etag(payload)
        return payload
    payload = {"data": data, "meta": meta_payload}
    store(key, payload)
    set_cache_headers(response, hit=False)
    response.headers["ETag"] = etag(payload)
    return payload


def flags_counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        for flag in row.get("flags") or []:
            counts[flag] = counts.get(flag, 0) + 1
    return counts
