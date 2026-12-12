"""OpenAPI artifact checks."""

import json
from pathlib import Path

SCHEMA = Path(__file__).parents[1] / "openapi.json"


def test_openapi_contains_approved_endpoints() -> None:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    paths = schema["paths"]

    for path in (
        "/api/v1/meta/datasets",
        "/api/v1/meta/regions",
        "/api/v1/indicators/{key}/summary",
        "/api/v1/indicators/{key}/trend",
        "/api/v1/indicators/{key}/map",
        "/api/v1/analytics/inequality",
        "/api/v1/analytics/burden-vs-rate",
        "/api/v1/analytics/service-cascade",
        "/api/v1/analytics/consistency/stunting",
        "/api/v1/insights",
        "/api/v1/data-quality",
    ):
        assert path in paths
    assert "/health" in paths
