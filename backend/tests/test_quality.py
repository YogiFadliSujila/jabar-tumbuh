"""Tests for the quality-flag taxonomy."""

from app.ingestion.quality import (
    BAD_DENOMINATOR,
    DENOMINATOR_VOLATILITY,
    OVER_100_INVALID,
    OVER_100_TARGET_ESTIMATE,
    classify_denominator,
    classify_denominator_median,
    classify_over_100,
)


def test_classify_over_100_boundaries() -> None:
    assert classify_over_100(None, max_estimate_pct=200) is None
    assert classify_over_100(100, max_estimate_pct=200) is None
    assert classify_over_100(100.01, max_estimate_pct=200) == OVER_100_TARGET_ESTIMATE
    assert classify_over_100(200, max_estimate_pct=200) == OVER_100_TARGET_ESTIMATE
    assert classify_over_100(200.01, max_estimate_pct=200) == OVER_100_INVALID
    assert classify_over_100(-5, max_estimate_pct=200) is None


def test_classify_denominator_boundaries() -> None:
    assert classify_denominator(None, 100_000, min_ratio=0.01) == BAD_DENOMINATOR
    assert classify_denominator(0, 100_000, min_ratio=0.01) == BAD_DENOMINATOR
    assert classify_denominator(62, 100_000, min_ratio=0.01, min_absolute=1000) == BAD_DENOMINATOR
    assert classify_denominator(999, 100_000, min_ratio=0.01, min_absolute=1000) == BAD_DENOMINATOR
    assert classify_denominator(1_000, 100_000, min_ratio=0.01) is None
    assert classify_denominator(999, 100_000, min_ratio=0.01) == BAD_DENOMINATOR


def test_classify_denominator_median_boundaries() -> None:
    assert classify_denominator_median(6_000, 20_000, min_ratio=0.3, max_ratio=4) is None
    assert (
        classify_denominator_median(5_999, 20_000, min_ratio=0.3, max_ratio=4)
        == DENOMINATOR_VOLATILITY
    )
    assert classify_denominator_median(80_000, 20_000, min_ratio=0.3, max_ratio=4) is None
    assert (
        classify_denominator_median(80_001, 20_000, min_ratio=0.3, max_ratio=4)
        == DENOMINATOR_VOLATILITY
    )
    assert classify_denominator_median(None, 20_000, min_ratio=0.3, max_ratio=4) is None
