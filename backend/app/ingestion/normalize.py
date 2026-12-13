"""Normalize raw Galura rows into tidy observations with quality flags."""

from __future__ import annotations

import logging
import math
import statistics
from dataclasses import dataclass, replace
from typing import Any

from app.core.config import get_settings
from app.ingestion.manifest import Dataset, Regions
from app.ingestion.quality import (
    BAD_DENOMINATOR,
    CEILING_100,
    DENOMINATOR_VOLATILITY,
    classify_denominator,
    classify_denominator_change,
    classify_over_100,
)

logger = logging.getLogger(__name__)


class NormalizationError(ValueError):
    """A raw row cannot be normalized safely."""


@dataclass(frozen=True)
class Observation:
    dataset_key: str
    region_code: int
    year: int
    category: str
    value: float
    unit: str | None
    flags: tuple[str, ...]
    source_row_id: int | None


def _reject(dataset: Dataset, row: dict[str, Any], message: str) -> NormalizationError:
    return NormalizationError(f"{dataset.key} row id={row.get('id', '?')}: {message}")


def parse_number(raw: Any, *, value_type: str, dataset: Dataset, row: dict[str, Any]) -> float:
    """Parse a numeric cell using value_type-specific separator rules.

    Percent/ratio values treat a comma as decimal (Indonesian format); counts
    treat a single comma/dot with exactly three trailing digits as thousands.
    Anything ambiguous or unparseable is a hard failure.
    """
    if isinstance(raw, bool) or raw is None:
        raise _reject(dataset, row, "missing numeric value")
    if isinstance(raw, int | float):
        number = float(raw)
    elif isinstance(raw, str):
        text = raw.strip()
        if not text:
            raise _reject(dataset, row, "empty numeric value")
        number = _parse_text_number(text, value_type, dataset, row)
    else:
        raise _reject(dataset, row, f"unsupported numeric type {type(raw).__name__}")

    if not math.isfinite(number):
        raise _reject(dataset, row, "non-finite numeric value")
    if value_type == "count" and not number.is_integer():
        number = _repair_thousands_float(number, dataset, row)
    return number


def _repair_thousands_float(number: float, dataset: Dataset, row: dict[str, Any]) -> float:
    """Repair count floats that carry a thousands separator (e.g. 14.962).

    The API occasionally serializes ``14.962`` (14,962) as a JSON float. Only
    exactly three fractional digits and a non-zero integer part qualify;
    anything else is an unsafe count and fails hard.
    """
    text = repr(number)
    fraction = text.split(".", 1)[1].rstrip("0") if "." in text else ""
    if number >= 1 and len(fraction) == 3:
        repaired = round(number * 1000)
        if math.isclose(repaired / 1000, number, rel_tol=0, abs_tol=1e-9):
            return float(repaired)
    raise _reject(dataset, row, f"non-integer count {number!r}")


def _parse_text_number(text: str, value_type: str, dataset: Dataset, row: dict[str, Any]) -> float:
    if value_type in {"percent", "ratio"}:
        return _parse_decimal(text, dataset, row)
    if value_type == "count":
        return _parse_count(text, dataset, row)
    raise _reject(dataset, row, f"unknown value_type {value_type!r}")


def _parse_decimal(text: str, dataset: Dataset, row: dict[str, Any]) -> float:
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            normalized = text.replace(".", "").replace(",", ".")
        else:
            normalized = text.replace(",", "")
    elif "," in text:
        normalized = text.replace(",", ".")
    else:
        normalized = text
    try:
        return float(normalized)
    except ValueError as exc:
        raise _reject(dataset, row, f"invalid decimal {text!r}") from exc


def _parse_count(text: str, dataset: Dataset, row: dict[str, Any]) -> float:
    if "," in text and "." in text:
        raise _reject(dataset, row, f"ambiguous count separators {text!r}")
    separator = "," if "," in text else "." if "." in text else None
    if separator is None:
        normalized = text
    else:
        parts = text.split(separator)
        if len(parts) != 2 or len(parts[1]) != 3 or not parts[0].isdigit():
            raise _reject(dataset, row, f"ambiguous count separator {text!r}")
        normalized = "".join(parts)
    try:
        return float(normalized)
    except ValueError as exc:
        raise _reject(dataset, row, f"invalid count {text!r}") from exc


def _coerce_int(value: Any, dataset: Dataset, row: dict[str, Any], field: str) -> int:
    if isinstance(value, bool) or value is None:
        raise _reject(dataset, row, f"missing {field}")
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError) as exc:
        raise _reject(dataset, row, f"invalid {field} {value!r}") from exc
    return number


def normalize_dataset(
    dataset: Dataset,
    rows: list[dict[str, Any]],
    *,
    regions: Regions,
) -> list[Observation]:
    """Normalize one dataset; raise on the first unsafe row."""
    settings = get_settings()
    valid_regions = {region.kode for region in regions.regions}
    observations: list[Observation] = []
    seen: set[tuple[int, int, str]] = set()

    for row in rows:
        region_code = _coerce_int(
            row.get("kode_kabupaten_kota"), dataset, row, "kode_kabupaten_kota"
        )
        if region_code not in valid_regions:
            raise _reject(dataset, row, f"unknown region {region_code}")
        year = _coerce_int(row.get("tahun"), dataset, row, "tahun")
        if dataset.years and not (dataset.years[0] <= year <= dataset.years[1]):
            raise _reject(
                dataset,
                row,
                f"year {year} outside manifest range {dataset.years}",
            )
        category = ""
        if dataset.category_field:
            category = str(row.get(dataset.category_field) or "").strip()
            if not category:
                raise _reject(dataset, row, f"missing category {dataset.category_field}")
        value = parse_number(
            row.get(dataset.value_field),
            value_type=dataset.value_type,
            dataset=dataset,
            row=row,
        )

        key = (region_code, year, category)
        if key in seen:
            raise _reject(dataset, row, f"duplicate key {key}")
        seen.add(key)

        raw_value = row.get(dataset.value_field)
        flags: list[str] = []
        if (
            dataset.value_type == "count"
            and isinstance(raw_value, float)
            and not raw_value.is_integer()
        ) or (
            dataset.value_type == "count"
            and isinstance(raw_value, str)
            and value >= 1000
            and any(separator in raw_value for separator in ".,")
        ):
            flags.append("number_format_repaired")
        if value == 0:
            flags.append("suspect_zero")
        if value < 0:
            flags.append("negative")
        if dataset.value_type == "percent":
            over_flag = classify_over_100(
                value, max_estimate_pct=settings.over_100_estimate_max_pct
            )
            if over_flag:
                flags.append(over_flag)
            if dataset.ceiling_years and year in dataset.ceiling_years and value == 100:
                flags.append(CEILING_100)
        observations.append(
            Observation(
                dataset_key=dataset.key,
                region_code=region_code,
                year=year,
                category=category,
                value=value,
                unit=dataset.unit,
                flags=tuple(flags),
                source_row_id=row.get("id"),
            )
        )

    if dataset.role == "denominator":
        observations = _flag_denominator_series(observations, dataset)
    observations = _apply_automatic_ceiling(observations, dataset)
    return sorted(observations, key=lambda item: (item.region_code, item.year, item.category))


def _apply_automatic_ceiling(
    observations: list[Observation], dataset: Dataset
) -> list[Observation]:
    """Warn and flag years where nearly every percentage is exactly 100.

    ``ceiling_years`` remains the explicit override for known artifacts; this
    detector catches new ceilings during sync (e.g. a future 100% reporting
    year) without hiding the value.
    """
    if dataset.value_type != "percent" or not observations:
        return observations
    settings = get_settings()
    by_year: dict[int, list[Observation]] = {}
    for observation in observations:
        by_year.setdefault(observation.year, []).append(observation)

    detected: set[int] = set()
    for year, group in by_year.items():
        if len(group) < settings.ceiling_auto_min_regions:
            continue
        share_100 = sum(item.value == 100 for item in group) / len(group)
        if share_100 >= settings.ceiling_auto_share:
            detected.add(year)
            if not dataset.ceiling_years or year not in dataset.ceiling_years:
                logger.warning(
                    "%s %s: %.0f%% baris bernilai 100 (n=%s); diduga ceiling_100",
                    dataset.key,
                    year,
                    share_100 * 100,
                    len(group),
                )
    if not detected:
        return observations
    return [
        replace(item, flags=tuple(dict.fromkeys((*item.flags, CEILING_100))))
        if item.year in detected and item.value == 100
        else item
        for item in observations
    ]


def _flag_denominator_series(
    observations: list[Observation], dataset: Dataset
) -> list[Observation]:
    settings = get_settings()
    by_region: dict[int, list[Observation]] = {}
    for observation in observations:
        by_region.setdefault(observation.region_code, []).append(observation)

    result: list[Observation] = []
    min_absolute = (
        settings.bad_denominator_min_balita_ditimbang
        if dataset.key == "balita_ditimbang_count"
        else None
    )
    for region_observations in by_region.values():
        ordered = sorted(region_observations, key=lambda item: item.year)
        positive = [item.value for item in ordered if item.value > 0]
        median = statistics.median(positive) if positive else None
        previous: Observation | None = None
        for observation in ordered:
            flags = set(observation.flags)
            if (
                classify_denominator(
                    observation.value,
                    median,
                    min_ratio=settings.bad_denominator_min_ratio,
                    min_absolute=min_absolute,
                )
                == BAD_DENOMINATOR
            ):
                flags.add(BAD_DENOMINATOR)
            if (
                previous is not None
                and observation.year - previous.year == 1
                and (
                    classify_denominator_change(
                        previous.value,
                        observation.value,
                        min_ratio=settings.denominator_volatility_min_ratio,
                        max_ratio=settings.denominator_volatility_max_ratio,
                    )
                    == DENOMINATOR_VOLATILITY
                )
            ):
                flags.add(DENOMINATOR_VOLATILITY)
            result.append(replace(observation, flags=tuple(sorted(flags))))
            previous = observation
    return result


def denominator_flags(
    observations: list[Observation],
) -> dict[tuple[int, int], tuple[str, ...]]:
    """Map region-year to denominator flags for propagation to derived ratios."""
    flags: dict[tuple[int, int], set[str]] = {}
    for observation in observations:
        relevant = {
            flag for flag in observation.flags if flag in {BAD_DENOMINATOR, DENOMINATOR_VOLATILITY}
        }
        if relevant:
            flags.setdefault((observation.region_code, observation.year), set()).update(relevant)
    return {key: tuple(sorted(value)) for key, value in flags.items()}
