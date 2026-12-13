"""Read-only database queries for the API."""

from __future__ import annotations

import math
import re
from typing import Any

import numpy as np
from sqlalchemy import text

from app.cache import get_cache
from app.core.config import get_settings
from app.db.database import get_engine
from app.ingestion.quality import SERIES_BREAK, classify_series_break

SEVERE_FLAGS = (
    "suspect_zero",
    "negative",
    "bad_denominator",
    "denominator_volatility",
    "over_100_invalid",
    "ceiling_100",
)
FLAG_SQL = (
    "array['suspect_zero','negative','bad_denominator','denominator_volatility',"
    "'over_100_invalid','ceiling_100']"
)
SEVERE_FLAGS_SET = frozenset(SEVERE_FLAGS)


def _flags(value: Any) -> set[str]:
    if isinstance(value, list):
        return set(value)
    if isinstance(value, str):
        return set(value.strip("{}").split(",")) if value.strip("{}") else set()
    return set(value or [])


def _is_usable(value: Any) -> bool:
    return not (_flags(value) & SEVERE_FLAGS_SET)


def _rows(query: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    with get_engine().connect() as connection:
        result = connection.execute(text(query), params or {})
        return [dict(row) for row in result.mappings()]


SERIES_BREAK_CARRY_YEARS = 1


def _series_break_events() -> list[dict[str, Any]]:
    """Detect sharp stunting changes while the weighing denominator is stable.

    The diagnostic uses the reported stunting percentage (the value shown in
    charts) and the weighing denominator. It is computed at read time so the
    marker follows the current data without a schema change or re-ingestion.
    """
    rows = _rows(
        """
        select p.region_code, r.nama as region_name, p.year,
               p.value::float8 as pct, b.value::float8 as weighed,
               p.flags || b.flags as flags
        from core.observation p
        join core.observation b
          on b.dataset_key = 'balita_ditimbang_count'
         and b.region_code = p.region_code
         and b.year = p.year
         and b.category = ''
        join core.region r on r.kode_kabupaten_kota = p.region_code
        where p.dataset_key = 'stunting_pct'
          and p.category = ''
        order by p.region_code, p.year
        """
    )
    settings = get_settings()
    events: list[dict[str, Any]] = []
    previous_by_region: dict[int, dict[str, Any]] = {}
    for row in rows:
        if not _is_usable(row.get("flags")):
            continue
        region_code = int(row["region_code"])
        previous = previous_by_region.get(region_code)
        if (
            previous is not None
            and int(row["year"]) == int(previous["year"]) + 1
            and classify_series_break(
                row["pct"],
                previous["pct"],
                row["weighed"],
                previous["weighed"],
                change_min=settings.series_break_change_min,
                denominator_change_max=settings.series_break_denominator_change_max,
            )
            == SERIES_BREAK
        ):
            pct_change = float(row["pct"]) / float(previous["pct"]) - 1
            weighed_change = float(row["weighed"]) / float(previous["weighed"]) - 1
            events.append(
                {
                    "region_code": region_code,
                    "region_name": row["region_name"],
                    "year": int(row["year"]),
                    "previous_year": int(previous["year"]),
                    "pct": round(float(row["pct"]), 4),
                    "previous_pct": round(float(previous["pct"]), 4),
                    "pct_change": round(pct_change, 4),
                    "weighed": float(row["weighed"]),
                    "previous_weighed": float(previous["weighed"]),
                    "weighed_change": round(weighed_change, 4),
                }
            )
        previous_by_region[region_code] = row
    events.sort(key=lambda item: (item["year"], item["region_code"]))
    return events


def _series_break_by_region(
    events: list[dict[str, Any]],
) -> dict[int, list[dict[str, Any]]]:
    grouped: dict[int, list[dict[str, Any]]] = {}
    for event in events:
        grouped.setdefault(int(event["region_code"]), []).append(event)
    return grouped


def _attach_series_breaks(
    rows: list[dict[str, Any]],
    events_by_region: dict[int, list[dict[str, Any]]],
    *,
    year_key: str = "year",
    region_key: str = "region_code",
    carry_years: int = SERIES_BREAK_CARRY_YEARS,
) -> None:
    """Attach the break marker to the break year and the following year(s)."""
    for row in rows:
        region_code = int(row.get(region_key) or 0)
        year = row.get(year_key)
        row["series_break_year"] = None
        if year is None:
            continue
        matches = [
            event
            for event in events_by_region.get(region_code, [])
            if int(event["year"]) <= int(year) <= int(event["year"]) + carry_years
        ]
        if not matches:
            continue
        latest = max(matches, key=lambda event: int(event["year"]))
        flags = _flags(row.get("flags"))
        flags.add(SERIES_BREAK)
        row["flags"] = sorted(flags)
        row["series_break_year"] = int(latest["year"])


def _attach_period_series_breaks(
    rows: list[dict[str, Any]],
    events_by_region: dict[int, list[dict[str, Any]]],
    *,
    from_year: int,
    to_year: int,
) -> None:
    """Mark a period change when any break occurred inside the period."""
    for row in rows:
        region_code = int(row.get("region_code") or 0)
        years = sorted(
            int(event["year"])
            for event in events_by_region.get(region_code, [])
            if from_year < int(event["year"]) <= to_year
        )
        row["series_break_year"] = years[0] if years else None
        row["series_break_years"] = years
        if years:
            flags = _flags(row.get("flags"))
            flags.add(SERIES_BREAK)
            row["flags"] = sorted(flags)


def series_breaks() -> dict[str, Any]:
    """Return the series-break audit list and thresholds."""
    events = _series_break_events()
    settings = get_settings()
    return {
        "events": events,
        "n_events": len(events),
        "n_regions": len({event["region_code"] for event in events}),
        "thresholds": {
            "pct_change_min": settings.series_break_change_min,
            "denominator_change_max": settings.series_break_denominator_change_max,
            "carry_years": SERIES_BREAK_CARRY_YEARS,
        },
    }


def data_version() -> int:
    cache = get_cache()
    cached = cache.get("system:data_version")
    if cached is not None:
        return int(cached)
    rows = _rows(
        "select coalesce(max(id), 0) as version from meta.sync_run where status = 'success'"
    )
    version = int(rows[0]["version"])
    cache.set("system:data_version", version, get_settings().data_version_ttl_seconds)
    return version


def list_datasets() -> list[dict[str, Any]]:
    return _rows(
        """
        select d.key, d.seq, d.slug, d.title, d.grp as "group", d.role, d.value_type,
               d.direction, d.unit, d.api_url, d.page_url, d.value_field,
               d.category_field, d.schema_verified, d.notes,
               a.year_min, a.year_max, a.rows
        from meta.dataset d
        left join (
          select dataset_key, min(year) year_min, max(year) year_max, count(*) rows
          from core.observation group by dataset_key
        ) a on a.dataset_key = d.key
        order by d.seq
        """
    )


_IDENTIFIER = re.compile(r"^[a-z_][a-z0-9_]*$")


def _identifier(value: str, *, qualified: bool = False) -> str:
    parts = value.split(".") if qualified else [value]
    if not parts or any(not _IDENTIFIER.fullmatch(part) for part in parts):
        raise ValueError(f"Unsafe SQL identifier: {value!r}")
    return ".".join(parts)


def get_indicator(key: str) -> dict[str, Any] | None:
    rows = _rows("select * from meta.dataset where key = :key", {"key": key})
    if rows:
        return {
            **rows[0],
            "kind": "raw",
            "source_view": "core.observation",
            "value_column": "value",
            "category_column": "category",
            "filter_column": None,
            "filter_value": None,
        }
    derived = _rows("select * from meta.derived_indicator where key = :key", {"key": key})
    if derived:
        return {**derived[0], "kind": "derived"}
    return None


def list_derived_indicators() -> list[dict[str, Any]]:
    return _rows(
        """
        select key, title, grp as "group", role, unit, value_type, direction,
               source_view, value_column, category_column, filter_column,
               filter_value, description
        from meta.derived_indicator
        order by grp, key
        """
    )


def _source(indicator: dict[str, Any]) -> tuple[str, str, str | None, str | None, str | None]:
    source = _identifier(indicator["source_view"], qualified=True)
    value = _identifier(indicator["value_column"])
    category = (
        _identifier(indicator["category_column"]) if indicator.get("category_column") else None
    )
    filter_column = (
        _identifier(indicator["filter_column"]) if indicator.get("filter_column") else None
    )
    filter_value = indicator.get("filter_value")
    return source, value, category, filter_column, filter_value


def _source_conditions(
    indicator: dict[str, Any],
    *,
    category: str | None,
) -> tuple[list[str], dict[str, Any]]:
    conditions: list[str] = []
    params: dict[str, Any] = {}
    if indicator["kind"] == "raw":
        conditions.append("dataset_key = :indicator")
        params["indicator"] = indicator["key"]
    elif indicator.get("filter_column"):
        conditions.append(f"{_identifier(indicator['filter_column'])} = :filter_value")
        params["filter_value"] = indicator["filter_value"]
    if category is not None and indicator.get("category_column"):
        conditions.append(f"{_identifier(indicator['category_column'])} = :category")
        params["category"] = category
    return conditions, params


def list_regions() -> list[dict[str, Any]]:
    return _rows(
        "select kode_kabupaten_kota as code, kode_provinsi as province_code, "
        "nama as name, tipe as type from core.region order by kode_kabupaten_kota"
    )


def list_years(indicator: str) -> list[int]:
    indicator_meta = get_indicator(indicator)
    if indicator_meta is None:
        return []
    source, _value, _category, _filter_column, _filter_value = _source(indicator_meta)
    conditions, params = _source_conditions(indicator_meta, category=None)
    where = (" where " + " and ".join(conditions)) if conditions else ""
    rows = _rows(
        f"select distinct year from {source}{where} order by year",
        params,
    )
    return [int(row["year"]) for row in rows]


def last_sync() -> dict[str, Any] | None:
    rows = _rows(
        """
        select id, dataset_key, started_at, finished_at, status, pages_fetched,
               rows_fetched, rows_upserted, source_hash, error
        from meta.sync_run
        order by started_at desc, id desc limit 1
        """
    )
    return rows[0] if rows else None


def observations(
    indicator: str,
    *,
    year: int | None = None,
    region: int | None = None,
    category: str | None = None,
    include_flagged: bool = False,
    page: int = 1,
    per_page: int = 100,
) -> dict[str, Any]:
    conditions = ["dataset_key = :indicator"]
    params: dict[str, Any] = {"indicator": indicator}
    if year is not None:
        conditions.append("year = :year")
        params["year"] = year
    if region is not None:
        conditions.append("region_code = :region")
        params["region"] = region
    if category is not None:
        conditions.append("category = :category")
        params["category"] = category
    if not include_flagged:
        conditions.append(f"not (flags && {FLAG_SQL})")
    where = " and ".join(conditions)
    total_rows = _rows(f"select count(*) as n from core.observation where {where}", params)
    total = int(total_rows[0]["n"])
    params.update({"limit": per_page, "offset": (page - 1) * per_page})
    rows = _rows(
        f"""
        select id, region_code, year, category, value::float8 as value, unit, flags,
               source_row_id
        from core.observation
        where {where}
        order by region_code, year, category
        limit :limit offset :offset
        """,
        params,
    )
    if indicator == "stunting_pct":
        events = _series_break_events()
        _attach_series_breaks(rows, _series_break_by_region(events))
    return {"rows": rows, "total": total, "page": page, "per_page": per_page}


def summary(
    indicator: str, *, year: int | None = None, category: str | None = None
) -> dict[str, Any]:
    indicator_meta = get_indicator(indicator)
    if indicator_meta is None:
        return {"n": 0, "n_total": 0, "n_excluded": 0, "flags": {}}
    source, value_column, _category, _filter_column, _filter_value = _source(indicator_meta)
    conditions, params = _source_conditions(indicator_meta, category=category)
    if year is not None:
        conditions.append("year = :year")
        params["year"] = year
    where = (" where " + " and ".join(conditions)) if conditions else ""
    rows = _rows(
        f"select year, {value_column}::float8 value, flags from {source}{where}",
        params,
    )
    usable = [row for row in rows if row["value"] is not None and _is_usable(row["flags"])]
    values = [row["value"] for row in usable]
    flags: dict[str, int] = {}
    for row in rows:
        for flag in row["flags"] or []:
            flags[flag] = flags.get(flag, 0) + 1
    n_total = len(rows)
    n_excluded = n_total - len(usable)
    if not values:
        return {"n": 0, "n_total": n_total, "n_excluded": n_excluded, "flags": flags}
    weighted = None
    if indicator == "stunting_pct" and year is not None:
        base_year = get_settings().weighted_base_year
        weighted_rows = _rows(
            "with base as ("
            "  select region_code, weighed as weight from mart.v_stunting_recompute "
            "  where year = :base_year and weighed > 0 "
            "  and not (flags && " + FLAG_SQL + ")"
            ") "
            "select sum(r.reported_pct * b.weight) / nullif(sum(b.weight),0) as weighted "
            "from mart.v_stunting_recompute r join base b using (region_code) "
            "where r.year = :year and not (r.flags && " + FLAG_SQL + ")",
            {"year": year, "base_year": base_year},
        )
        weighted = weighted_rows[0]["weighted"]
    return {
        "n": len(values),
        "n_total": n_total,
        "n_excluded": n_excluded,
        "min": round(float(min(values)), 4),
        "median": round(float(np.median(values)), 4),
        "max": round(float(max(values)), 4),
        "mean": round(float(np.mean(values)), 4),
        "weighted_mean": round(float(weighted), 4) if weighted is not None else None,
        "flags": flags,
    }


def trend(
    indicator: str, *, region: int | None = None, category: str | None = None
) -> list[dict[str, Any]]:
    indicator_meta = get_indicator(indicator)
    if indicator_meta is None:
        return []
    source, value_column, _category, _filter_column, _filter_value = _source(indicator_meta)
    conditions, params = _source_conditions(indicator_meta, category=category)
    if region is not None:
        conditions.append("region_code = :region")
        params["region"] = region
    where = (" where " + " and ".join(conditions)) if conditions else ""
    rows = _rows(
        f"select year, {value_column}::float8 value, flags from {source}{where} order by year",
        params,
    )
    by_year: dict[int, list[float]] = {}
    totals: dict[int, int] = {}
    flag_counts: dict[int, dict[str, int]] = {}
    for row in rows:
        year = int(row["year"])
        totals[year] = totals.get(year, 0) + 1
        year_flags = flag_counts.setdefault(year, {})
        for flag in row["flags"] or []:
            year_flags[flag] = year_flags.get(flag, 0) + 1
        if row["value"] is not None and _is_usable(row["flags"]):
            by_year.setdefault(year, []).append(row["value"])
    result = []
    for year, values in sorted(by_year.items()):
        result.append(
            {
                "year": year,
                "n": len(values),
                "n_total": totals.get(year, len(values)),
                "n_excluded": totals.get(year, len(values)) - len(values),
                "median": round(float(np.median(values)), 4),
                "q1": round(float(np.percentile(values, 25)), 4),
                "q3": round(float(np.percentile(values, 75)), 4),
                "flags": flag_counts.get(year, {}),
            }
        )
    if indicator == "stunting_pct":
        events = _series_break_events()
        by_year: dict[int, int] = {}
        for event in events:
            by_year[int(event["year"])] = by_year.get(int(event["year"]), 0) + 1
        for point in result:
            count = by_year.get(int(point["year"]), 0)
            if count:
                point["flags"][SERIES_BREAK] = count
    return result


def weighted_stunting_trend(*, region: int | None = None) -> list[dict[str, Any]]:
    base_year = get_settings().weighted_base_year
    base_conditions = ["year = :base_year", "weighed > 0", "not (flags && " + FLAG_SQL + ")"]
    trend_conditions = ["not (r.flags && " + FLAG_SQL + ")"]
    params: dict[str, Any] = {"base_year": base_year}
    if region is not None:
        base_conditions.append("region_code = :region")
        trend_conditions.append("r.region_code = :region")
        params["region"] = region
    return _rows(
        "with base as ("
        "  select region_code, weighed as weight from mart.v_stunting_recompute where "
        + " and ".join(base_conditions)
        + ") "
        "select r.year, count(*) as n, "
        "sum(r.reported_pct * b.weight) / nullif(sum(b.weight), 0) as weighted_mean "
        "from mart.v_stunting_recompute r join base b using (region_code) where "
        + " and ".join(trend_conditions)
        + " group by r.year order by r.year",
        params,
    )


def map_values(indicator: str, year: int, *, category: str | None = None) -> list[dict[str, Any]]:
    indicator_meta = get_indicator(indicator)
    if indicator_meta is None:
        return []
    source, value_column, _category_column, _filter_column, _filter_value = _source(indicator_meta)
    conditions, params = _source_conditions(indicator_meta, category=category)
    conditions.append("year = :year")
    params["year"] = year
    if indicator_meta["kind"] == "raw":
        where = " and ".join(f"o.{item}" for item in conditions)
        query = (
            "select o.region_code, o.year, r.nama as region_name, "
            f"o.{value_column}::float8 as raw_value, o.flags "
            "from core.observation o "
            "join core.region r on r.kode_kabupaten_kota = o.region_code "
            f"where {where}"
        )
    else:
        where = (" where " + " and ".join(conditions)) if conditions else ""
        query = (
            "select region_code, year, region_name, "
            f"{value_column}::float8 as raw_value, flags "
            f"from {source}{where}"
        )
    rows = _rows(query + " order by raw_value desc nulls last", params)
    for row in rows:
        row["usable"] = row["raw_value"] is not None and _is_usable(row["flags"])
        row["value"] = row["raw_value"] if row["usable"] else None
    if indicator == "stunting_pct":
        events = _series_break_events()
        _attach_series_breaks(rows, _series_break_by_region(events))
    return rows


def _gini(values: list[float]) -> float:
    ordered = sorted(value for value in values if value >= 0)
    if not ordered or sum(ordered) == 0:
        return math.nan
    n = len(ordered)
    cumulative = sum((index + 1) * value for index, value in enumerate(ordered))
    return (2 * cumulative) / (n * sum(ordered)) - (n + 1) / n


def inequality(indicator: str) -> list[dict[str, Any]]:
    rows = _rows(
        "select year, value::float8 value from core.observation "
        "where dataset_key = :indicator and not (flags && " + FLAG_SQL + ")",
        {"indicator": indicator},
    )
    by_year: dict[int, list[float]] = {}
    for row in rows:
        by_year.setdefault(int(row["year"]), []).append(row["value"])
    result = []
    for year, values in sorted(by_year.items()):
        p10, p90 = np.percentile(values, [10, 90])
        result.append(
            {
                "year": year,
                "n": len(values),
                "median": round(float(np.median(values)), 4),
                "range": round(float(max(values) - min(values)), 4),
                "cv": round(float(np.std(values, ddof=1) / np.mean(values)), 4),
                "gini": round(_gini(values), 4),
                "p90_p10": round(float(p90 / p10), 4) if p10 else None,
            }
        )
    return result


def burden_vs_rate(year: int) -> list[dict[str, Any]]:
    rows = _rows(
        """
        select p.region_code, p.year, r.nama as region_name, p.value::float8 as pct,
               c.value::float8 as stunting_count, p.flags || c.flags as flags
        from core.observation p
        join core.observation c
          on c.dataset_key = 'stunting_count' and c.region_code = p.region_code
         and c.year = p.year and c.category = ''
        join core.region r on r.kode_kabupaten_kota = p.region_code
        where p.dataset_key = 'stunting_pct' and p.year = :year and p.category = ''
          and not (p.flags && """
        + FLAG_SQL
        + """)
          and not (c.flags && """
        + FLAG_SQL
        + """)
        order by p.value desc
        """,
        {"year": year},
    )
    events = _series_break_events()
    _attach_series_breaks(rows, _series_break_by_region(events))
    return rows


def consistency_stunting() -> dict[str, Any]:
    rows = _rows(
        "select region_code, region_name, year, reported_pct::float8 reported_pct, "
        "computed_pct::float8 computed_pct, diff_pp::float8 diff_pp, flags "
        "from mart.v_stunting_recompute order by year, region_code"
    )
    bad_flags = {"bad_denominator"}
    valid = [row for row in rows if not (set(row.get("flags") or []) & bad_flags)]
    excluded = [row for row in rows if set(row.get("flags") or []) & bad_flags]
    deviations = [row for row in valid if abs(row["diff_pp"] or 0) > 2]
    values = [row["diff_pp"] for row in valid if row["diff_pp"] is not None]
    return {
        "n": len(valid),
        "total_pairs": len(rows),
        "excluded": excluded,
        "mean_diff_pp": round(float(np.mean(values)), 4) if values else None,
        "mae_pp": round(float(np.mean(np.abs(values))), 4) if values else None,
        "p90_abs_diff_pp": round(float(np.percentile(np.abs(values), 90)), 4) if values else None,
        "max_abs_diff_pp": round(float(np.max(np.abs(values))), 4) if values else None,
        "within_2pp": sum(abs(value) <= 2 for value in values),
        "deviations": deviations,
        "points": valid,
    }


def service_cascade(year: int) -> list[dict[str, Any]]:
    rows = _rows(
        "select region_code, category, value::float8 value, flags from core.observation "
        "where dataset_key = 'anc_visit_pct' and year = :year",
        {"year": year},
    )
    names = {region["code"]: region["name"] for region in list_regions()}
    pivot: dict[int, dict[str, float]] = {}
    row_flags: dict[int, dict[str, list[str]]] = {}
    for row in rows:
        region_code = int(row["region_code"])
        category = row["category"]
        pivot.setdefault(region_code, {})[category] = (
            row["value"] if _is_usable(row["flags"]) else None
        )
        row_flags.setdefault(region_code, {})[category] = list(row["flags"] or [])
    result = []
    for region_code, values in pivot.items():
        k1, k4, k6 = values.get("K1"), values.get("K4"), values.get("K6")
        combined = sorted(
            {flag for flags in row_flags.get(region_code, {}).values() for flag in flags}
        )
        result.append(
            {
                "region_code": region_code,
                "region_name": names.get(region_code),
                "K1": k1,
                "K4": k4,
                "K6": k6,
                "gap_k1_k4": round(k1 - k4, 4) if k1 is not None and k4 is not None else None,
                "gap_k4_k6": round(k4 - k6, 4) if k4 is not None and k6 is not None else None,
                "flags": combined,
                "category_flags": row_flags.get(region_code, {}),
            }
        )
    return result


def fe_coverage(year: int) -> list[dict[str, Any]]:
    rows = _rows(
        "select region_code, region_name, tablet_type, coverage_pct::float8 coverage, flags "
        "from mart.v_fe_coverage where year = :year order by region_code, tablet_type",
        {"year": year},
    )
    for row in rows:
        row["usable"] = row["coverage"] is not None and _is_usable(row["flags"])
        row["raw_coverage"] = row["coverage"]
        if not row["usable"]:
            row["coverage"] = None
    return rows


def yearly_change(from_year: int, to_year: int) -> list[dict[str, Any]]:
    rows = _rows(
        """
        select a.region_code, r.nama as region_name,
               a.value::float8 as from_pct, b.value::float8 as to_pct,
               (b.value - a.value)::float8 as change_pp,
               a.flags || b.flags as flags
        from core.observation a
        join core.observation b
          on b.dataset_key = 'stunting_pct' and b.region_code = a.region_code
         and b.category = '' and b.year = :to_year
        join core.region r on r.kode_kabupaten_kota = a.region_code
        where a.dataset_key = 'stunting_pct' and a.category = '' and a.year = :from_year
          and not (a.flags && """
        + FLAG_SQL
        + """)
          and not (b.flags && """
        + FLAG_SQL
        + """)
        order by change_pp
        """,
        {"from_year": from_year, "to_year": to_year},
    )
    events = _series_break_events()
    _attach_period_series_breaks(
        rows,
        _series_break_by_region(events),
        from_year=from_year,
        to_year=to_year,
    )
    return rows


def year_options() -> dict[str, list[int]]:
    rows = _rows(
        "select dataset_key, array_agg(distinct year order by year) as years "
        "from core.observation group by dataset_key"
    )
    return {row["dataset_key"]: [int(year) for year in row["years"]] for row in rows}


def quality_summary() -> list[dict[str, Any]]:
    return _rows(
        """
        select dataset_key, flag, count(*) as rows
        from core.observation, unnest(flags) as flag
        group by dataset_key, flag
        order by dataset_key, flag
        """
    )


def insights(status: str | None = None) -> list[dict[str, Any]]:
    if status:
        return _rows(
            "select id, title, statement, evidence, method, n_obs, confidence, "
            "chart_id, status, data_version, computed_at from mart.insight "
            "where status = :status order by id",
            {"status": status},
        )
    return _rows(
        "select id, title, statement, evidence, method, n_obs, confidence, "
        "chart_id, status, data_version, computed_at from mart.insight order by id"
    )


def insight(insight_id: str) -> dict[str, Any] | None:
    rows = _rows(
        "select id, title, statement, evidence, method, n_obs, confidence, "
        "chart_id, status, data_version, computed_at from mart.insight where id = :id",
        {"id": insight_id},
    )
    return rows[0] if rows else None
