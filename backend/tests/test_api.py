"""Contract tests for the read API (requires a synced test/dev database)."""

import os

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app

DATABASE_AVAILABLE = bool(get_settings().database_url) and (
    bool(os.environ.get("TEST_DATABASE_URL")) or bool(get_settings().database_url)
)
REQUIRE_DB_TESTS = os.environ.get("REQUIRE_DB_TESTS") == "1"
pytestmark = pytest.mark.skipif(
    not DATABASE_AVAILABLE and not REQUIRE_DB_TESTS,
    reason="set DATABASE_URL (or TEST_DATABASE_URL) with a synced database",
)

client = TestClient(app)


def test_meta_endpoints() -> None:
    datasets = client.get("/api/v1/meta/datasets")
    regions = client.get("/api/v1/meta/regions")
    years = client.get("/api/v1/meta/years?indicator=stunting_pct")

    assert datasets.status_code == 200
    assert datasets.json()["meta"]["n"] == 22
    assert regions.status_code == 200
    assert regions.json()["meta"]["n"] == 27
    assert years.status_code == 200
    assert 2014 in years.json()["data"]


def test_derived_indicator_endpoints() -> None:
    derived = client.get("/api/v1/meta/derived")
    assert derived.status_code == 200
    assert derived.json()["meta"]["n"] >= 13

    underweight = client.get("/api/v1/indicators/underweight_pct/summary?year=2024")
    assert underweight.status_code == 200
    assert underweight.json()["data"]["n"] == 27
    assert underweight.json()["data"]["median"] > 0

    trend = client.get("/api/v1/indicators/underweight_pct/trend")
    assert trend.status_code == 200
    assert {point["year"] for point in trend.json()["data"]} >= {2019, 2024}

    map_response = client.get("/api/v1/indicators/puskesmas_per_10000_balita/map?year=2024")
    assert map_response.status_code == 200
    assert map_response.json()["meta"]["n"] == 27

    gap = client.get("/api/v1/indicators/sanitasi_gap_pct/summary?year=2024")
    assert gap.status_code == 200
    assert 4 <= gap.json()["data"]["median"] <= 5

    years = client.get("/api/v1/meta/years?indicator=underweight_pct")
    assert years.status_code == 200
    assert 2024 in years.json()["data"]


def test_indicator_endpoints_and_cache() -> None:
    path = "/api/v1/indicators/stunting_pct/summary?year=2024"
    first = client.get(path)
    second = client.get(path)

    assert first.status_code == 200
    assert first.headers["x-cache"] == "MISS"
    assert first.json()["meta"]["n"] == 27
    assert second.status_code == 200
    assert second.headers["x-cache"] == "HIT"
    assert second.json()["meta"]["cache"]["hit"] is True
    assert second.headers.get("etag")


def test_map_and_trend_are_flag_aware() -> None:
    map_response = client.get("/api/v1/indicators/stunting_pct/map?year=2024")
    map_2014 = client.get("/api/v1/indicators/stunting_pct/map?year=2014")
    trend_response = client.get("/api/v1/indicators/stunting_pct/trend")
    bblr_trend = client.get("/api/v1/indicators/bblr_pct/trend")

    assert map_response.status_code == 200
    assert len(map_response.json()["data"]) == 27
    assert map_response.json()["meta"]["n"] == 27

    assert map_2014.status_code == 200
    rows_2014 = map_2014.json()["data"]
    assert len(rows_2014) == 27
    assert map_2014.json()["meta"]["n"] == 25
    unavailable = [row for row in rows_2014 if row["value"] is None]
    assert len(unavailable) == 2
    assert all("suspect_zero" in row["flags"] for row in unavailable)

    assert trend_response.status_code == 200
    points = trend_response.json()["data"]
    assert len(points) == 11
    point_2014 = next(point for point in points if point["year"] == 2014)
    assert point_2014["n"] == 25
    assert point_2014["n_total"] == 27
    assert point_2014["n_excluded"] == 2
    assert point_2014["flags"]["suspect_zero"] == 2
    assert trend_response.json()["meta"]["flags"]["suspect_zero"] == 2

    assert bblr_trend.status_code == 200
    bblr_2023 = next(point for point in bblr_trend.json()["data"] if point["year"] == 2023)
    assert bblr_2023["n"] == 20
    assert bblr_2023["n_total"] == 27
    assert bblr_2023["n_excluded"] == 7


def test_observations_pagination_and_filters() -> None:
    response = client.get("/api/v1/observations?indicator=stunting_pct&year=2024&per_page=5&page=2")

    assert response.status_code == 200
    body = response.json()
    assert len(body["data"]) == 5
    assert body["meta"]["pagination"]["page"] == 2
    assert body["meta"]["n"] == 27


def test_analytics_endpoints() -> None:
    paths = [
        "/api/v1/analytics/inequality?indicator=stunting_pct",
        "/api/v1/analytics/burden-vs-rate?year=2024",
        "/api/v1/analytics/consistency/stunting",
        "/api/v1/analytics/service-cascade?year=2024",
        "/api/v1/analytics/fe-coverage?year=2018",
        "/api/v1/analytics/series-breaks",
        "/api/v1/analytics/yearly-change?from=2019&to=2024",
        "/api/v1/data-quality",
    ]
    for path in paths:
        response = client.get(path)
        assert response.status_code == 200, path
        assert "data" in response.json()

    cascade = client.get("/api/v1/analytics/service-cascade?year=2024").json()
    assert cascade["meta"]["flags"]["over_100_target_estimate"] > 0
    assert all("flags" in row for row in cascade["data"])

    burden = client.get("/api/v1/analytics/burden-vs-rate?year=2024").json()
    assert len(burden["data"]) == 27
    assert all("flags" in row for row in burden["data"])

    change = client.get("/api/v1/analytics/yearly-change?from=2019&to=2024").json()
    assert len(change["data"]) == 27
    assert all("flags" in row for row in change["data"])


def test_series_break_marker_and_carry() -> None:
    audit = client.get("/api/v1/analytics/series-breaks")
    assert audit.status_code == 200
    data = audit.json()["data"]
    assert data["thresholds"]["pct_change_min"] == 0.5
    assert data["thresholds"]["denominator_change_max"] == 0.1
    assert data["n_events"] >= 1
    event = data["events"][0]
    region_code = event["region_code"]
    year = event["year"]

    map_response = client.get(f"/api/v1/indicators/stunting_pct/map?year={year}")
    row = next(item for item in map_response.json()["data"] if item["region_code"] == region_code)
    assert "series_break" in row["flags"]
    assert row["series_break_year"] == year

    next_rows = client.get(f"/api/v1/indicators/stunting_pct/map?year={year + 1}").json()["data"]
    next_row = next((item for item in next_rows if item["region_code"] == region_code), None)
    if next_row is not None:
        assert next_row["series_break_year"] == year

    change = client.get("/api/v1/analytics/yearly-change?from=2019&to=2024").json()
    change_row = next(item for item in change["data"] if item["region_code"] == region_code)
    assert "series_break" in change_row["flags"]
    assert year in change_row["series_break_years"]


def test_insights() -> None:
    listing = client.get("/api/v1/insights?status=validated")
    detail = client.get("/api/v1/insights/INS-001")

    assert listing.status_code == 200
    assert listing.json()["meta"]["n"] == 9
    assert all(row["status"] == "validated" for row in listing.json()["data"])
    candidates = client.get("/api/v1/insights?status=candidate")
    assert candidates.status_code == 200
    assert candidates.json()["meta"]["n"] >= 4
    assert detail.status_code == 200
    assert detail.json()["data"]["id"] == "INS-001"


def test_unknown_indicator_and_invalid_param() -> None:
    unknown = client.get("/api/v1/indicators/tidak_ada/summary")
    invalid = client.get("/api/v1/observations?indicator=stunting_pct&page=0")

    assert unknown.status_code == 404
    assert unknown.json()["error"]["code"] == "http_error"
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "invalid_param"


def test_consistency_excludes_bad_denominators() -> None:
    response = client.get("/api/v1/analytics/consistency/stunting?test=1")

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["n"] == 160
    assert data["total_pairs"] == 162
    assert len(data["excluded"]) == 2
    assert data["mae_pp"] < 2


def test_admin_sync_is_disabled() -> None:
    response = client.post("/api/v1/admin/sync")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "http_error"


def test_cors_preflight() -> None:
    response = client.options(
        "/api/v1/meta/datasets",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_preview_origin_is_scoped() -> None:
    preview = "https://jabar-tumbuh-git-phase3b-2c-1-yogis-projects-b1fa4244.vercel.app"
    accepted = client.options(
        "/api/v1/meta/datasets",
        headers={"Origin": preview, "Access-Control-Request-Method": "GET"},
    )
    rejected = client.options(
        "/api/v1/meta/datasets",
        headers={
            "Origin": "https://evil.vercel.app",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert accepted.status_code == 200
    assert accepted.headers["access-control-allow-origin"] == preview
    assert rejected.status_code == 400
    assert "access-control-allow-origin" not in rejected.headers
