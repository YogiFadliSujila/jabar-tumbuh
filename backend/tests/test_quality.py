"""Tests for the quality-flag taxonomy."""

from app.ingestion.quality import (
    BAD_DENOMINATOR,
    DENOMINATOR_VOLATILITY,
    OVER_100_INVALID,
    OVER_100_TARGET_ESTIMATE,
    SERIES_BREAK,
    classify_denominator,
    classify_denominator_median,
    classify_over_100,
    classify_series_break,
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


def test_classify_series_break_boundaries() -> None:
    assert (
        classify_series_break(
            1.59,
            4.78,
            340_739,
            325_557,
            change_min=0.5,
            denominator_change_max=0.1,
        )
        == SERIES_BREAK
    )
    # A 50% change is inclusive; 49.9% is not.
    assert (
        classify_series_break(
            2.505,
            5.0,
            10_000,
            10_000,
            change_min=0.5,
            denominator_change_max=0.1,
        )
        is None
    )
    assert (
        classify_series_break(
            2.5,
            5.0,
            10_000,
            10_000,
            change_min=0.5,
            denominator_change_max=0.1,
        )
        == SERIES_BREAK
    )
    # Denominator moves just outside the stability band.
    assert (
        classify_series_break(
            1.5,
            5.0,
            11_001,
            10_000,
            change_min=0.5,
            denominator_change_max=0.1,
        )
        is None
    )
    assert (
        classify_series_break(
            1.5,
            5.0,
            11_000,
            10_000,
            change_min=0.5,
            denominator_change_max=0.1,
        )
        == SERIES_BREAK
    )
    assert (
        classify_series_break(
            None,
            5.0,
            10_000,
            10_000,
            change_min=0.5,
            denominator_change_max=0.1,
        )
        is None
    )
