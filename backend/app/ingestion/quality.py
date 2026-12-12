"""Quality-flag helpers shared by ingestion and profiling."""

OVER_100_TARGET_ESTIMATE = "over_100_target_estimate"
OVER_100_INVALID = "over_100_invalid"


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
