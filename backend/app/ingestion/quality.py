"""Quality-flag helpers shared by ingestion and profiling."""

OVER_100_TARGET_ESTIMATE = "over_100_target_estimate"
OVER_100_INVALID = "over_100_invalid"
BAD_DENOMINATOR = "bad_denominator"
DENOMINATOR_VOLATILITY = "denominator_volatility"
CEILING_100 = "ceiling_100"


def classify_over_100(value: float | None, *, max_estimate_pct: float) -> str | None:
    """Classify a percentage above 100 as plausible target estimate or invalid.

    ``max_estimate_pct`` is a screening threshold from settings, not a clinical
    limit. Values between 100 and the threshold keep a target-estimate flag;
    values above it are treated as invalid.
    """
    if value is None:
        return None
    if value > max_estimate_pct:
        return OVER_100_INVALID
    if value > 100:
        return OVER_100_TARGET_ESTIMATE
    return None


def classify_denominator(
    value: float | None,
    region_median: float | None,
    *,
    min_ratio: float,
    min_absolute: float | None = None,
) -> str | None:
    """Flag a denominator that is missing, non-positive, or implausibly small."""
    if value is None or value <= 0:
        return BAD_DENOMINATOR
    if min_absolute is not None and value < min_absolute:
        return BAD_DENOMINATOR
    if region_median and region_median > 0 and value < min_ratio * region_median:
        return BAD_DENOMINATOR
    return None


def classify_denominator_median(
    value: float | None,
    region_median: float | None,
    *,
    min_ratio: float,
    max_ratio: float,
) -> str | None:
    """Flag a denominator that deviates from its own region's median.

    This replaces the old year-over-year rule: a single anomalous year (for
    example Tasikmalaya 2022) is flagged, while the following recovery year is
    not automatically flagged.
    """
    if value is None or region_median is None or value <= 0 or region_median <= 0:
        return None
    ratio = value / region_median
    if ratio < min_ratio or ratio > max_ratio:
        return DENOMINATOR_VOLATILITY
    return None
