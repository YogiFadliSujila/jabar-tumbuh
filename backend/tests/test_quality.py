"""Tests for the quality-flag taxonomy."""

from app.ingestion.quality import (
    OVER_100_INVALID,
    OVER_100_TARGET_ESTIMATE,
    classify_over_100,
)


def test_classify_over_100_boundaries() -> None:
    assert classify_over_100(None, max_estimate_pct=200) is None
    assert classify_over_100(100, max_estimate_pct=200) is None
    assert classify_over_100(100.01, max_estimate_pct=200) == OVER_100_TARGET_ESTIMATE
    assert classify_over_100(200, max_estimate_pct=200) == OVER_100_TARGET_ESTIMATE
    assert classify_over_100(200.01, max_estimate_pct=200) == OVER_100_INVALID
    assert classify_over_100(-5, max_estimate_pct=200) is None
