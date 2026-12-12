#!/usr/bin/env python
"""Profile the raw Galura snapshots and write a Markdown/JSON report.

Reads ``data/raw/<key>.json`` produced by ``scripts/download_datasets.py``.
Outputs default to ``notebooks/profile_datasets.md`` and
``notebooks/profile_datasets.json`` (small summaries, safe to commit).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import statistics
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_settings  # noqa: E402
from app.ingestion.quality import (  # noqa: E402
    OVER_100_INVALID,
    OVER_100_TARGET_ESTIMATE,
    classify_over_100,
)

logger = logging.getLogger("profile_datasets")
OVER_100_BUCKETS = ("100-110", "110-125", "125-150", "150-200", ">200")

DIMENSION_FIELDS = {
    "id",
    "kode_provinsi",
    "nama_provinsi",
    "kode_kabupaten_kota",
    "nama_kabupaten_kota",
    "satuan",
    "tahun",
}
KNOWN_CATEGORY_FIELDS = {"kategori_gizi_buruk", "jenis_tablet", "jenis_kunjungan"}
EXPECTED_REGION_CODES = {f"32{code:02d}" for code in range(1, 19)} | {
    f"32{code:02d}" for code in range(71, 80)
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "config" / "datasets.yaml")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument(
        "--output-md", type=Path, default=ROOT / "notebooks" / "profile_datasets.md"
    )
    parser.add_argument(
        "--output-json", type=Path, default=ROOT / "notebooks" / "profile_datasets.json"
    )
    return parser.parse_args(argv)


def to_number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        if "," in text and "." not in text:
            text = text.replace(",", ".")
        try:
            return float(text)
        except ValueError:
            return None
    return None


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def sha256_rows(rows: list[dict[str, Any]]) -> str:
    canonical = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )
    return hashlib.sha256(canonical).hexdigest()


def infer_fields(columns: list[str], dataset: dict[str, Any]) -> tuple[str, list[str]]:
    category_fields = [
        column
        for column in columns
        if column in KNOWN_CATEGORY_FIELDS or column == dataset.get("category_field")
    ]
    category_fields = list(dict.fromkeys(category_fields))
    value_field = dataset.get("value_field")
    if value_field not in columns:
        candidates = [
            column
            for column in columns
            if column not in DIMENSION_FIELDS and column not in category_fields
        ]
        if len(candidates) != 1:
            raise ValueError(
                f"Cannot infer value field for {dataset['key']}: candidates={candidates}"
            )
        value_field = candidates[0]
    return value_field, category_fields


def key_of(row: dict[str, Any], category_fields: list[str]) -> tuple[Any, ...]:
    return (
        str(row.get("kode_kabupaten_kota")),
        int(row.get("tahun")),
        *(str(row.get(field)) for field in category_fields),
    )


def over_100_bucket(value: float) -> str:
    if value <= 110:
        return "100-110"
    if value <= 125:
        return "110-125"
    if value <= 150:
        return "125-150"
    if value <= 200:
        return "150-200"
    return ">200"


def profile_dataset(
    dataset: dict[str, Any],
    record: dict[str, Any],
    *,
    max_estimate_pct: float,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = record["data"]
    columns: list[str] = record["columns"]
    value_field, category_fields = infer_fields(columns, dataset)

    numeric_values: list[float] = []
    missing = 0
    non_numeric: Counter[str] = Counter()
    zeros = 0
    negatives = 0
    over_100 = 0
    over_100_target = 0
    over_100_invalid = 0
    over_100_buckets: Counter[str] = Counter()
    zero_examples: list[dict[str, Any]] = []
    negative_examples: list[dict[str, Any]] = []
    over_100_examples: list[dict[str, Any]] = []
    values_by_group: dict[tuple[Any, ...], list[tuple[float, dict[str, Any]]]] = defaultdict(list)
    group_region_counts: Counter[tuple[Any, ...]] = Counter()
    by_region: dict[str, set[str]] = defaultdict(set)
    by_year: Counter[int] = Counter()
    categories_by_year: dict[int, set[str]] = defaultdict(set)
    duplicate_keys: Counter[tuple[Any, ...]] = Counter()
    id_counts: Counter[Any] = Counter()

    for row in rows:
        region_code = str(row.get("kode_kabupaten_kota"))
        year = int(row.get("tahun"))
        by_region[region_code].add(str(row.get("nama_kabupaten_kota")))
        by_year[year] += 1
        id_counts[row.get("id")] += 1
        category_values = tuple(str(row.get(field)) for field in category_fields)
        for field, value in zip(category_fields, category_values, strict=True):
            categories_by_year[year].add(f"{field}={value}")
        duplicate_keys[key_of(row, category_fields)] += 1

        raw_value = row.get(value_field)
        number = to_number(raw_value)
        if number is None:
            if raw_value is None or (isinstance(raw_value, str) and not raw_value.strip()):
                missing += 1
            else:
                non_numeric[str(raw_value)] += 1
            continue
        numeric_values.append(number)
        if number == 0:
            zeros += 1
            if len(zero_examples) < 5:
                zero_examples.append(
                    {
                        "kode_kabupaten_kota": row.get("kode_kabupaten_kota"),
                        "nama_kabupaten_kota": row.get("nama_kabupaten_kota"),
                        "tahun": row.get("tahun"),
                        "kategori": {field: row.get(field) for field in category_fields},
                        "nilai": number,
                    }
                )
        if number < 0:
            negatives += 1
            if len(negative_examples) < 5:
                negative_examples.append(
                    {
                        "kode_kabupaten_kota": row.get("kode_kabupaten_kota"),
                        "tahun": row.get("tahun"),
                        "nilai": number,
                    }
                )
        if dataset.get("value_type") == "percent" and number > 100:
            over_100 += 1
            flag = classify_over_100(number, max_estimate_pct=max_estimate_pct)
            if flag == OVER_100_TARGET_ESTIMATE:
                over_100_target += 1
            elif flag == OVER_100_INVALID:
                over_100_invalid += 1
            over_100_buckets[over_100_bucket(number)] += 1
            if len(over_100_examples) < 5:
                over_100_examples.append(
                    {
                        "kode_kabupaten_kota": row.get("kode_kabupaten_kota"),
                        "nama_kabupaten_kota": row.get("nama_kabupaten_kota"),
                        "tahun": row.get("tahun"),
                        "kategori": {field: row.get(field) for field in category_fields},
                        "nilai": number,
                        "flag": flag,
                    }
                )
        values_by_group[(year, *category_values)].append((number, row))
        group_region_counts[(year, *category_values)] += 1

    years = sorted(by_year)
    all_categories = {category for values in categories_by_year.values() for category in values}
    expected_grid = len(EXPECTED_REGION_CODES) * len(years) * max(1, len(all_categories))
    expected_regions = EXPECTED_REGION_CODES
    actual_regions = set(by_region)
    duplicate_count = sum(count - 1 for count in duplicate_keys.values() if count > 1)
    duplicate_examples = [list(key) for key, count in duplicate_keys.most_common(3) if count > 1]

    outliers: list[dict[str, Any]] = []
    for _group_key, group_values in values_by_group.items():
        numbers = [item[0] for item in group_values]
        if len(numbers) < 5:
            continue
        q1 = percentile(numbers, 0.25)
        q3 = percentile(numbers, 0.75)
        iqr = q3 - q1
        low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        for number, row in group_values:
            if number < low or number > high:
                outliers.append(
                    {
                        "kode_kabupaten_kota": row.get("kode_kabupaten_kota"),
                        "nama_kabupaten_kota": row.get("nama_kabupaten_kota"),
                        "tahun": row.get("tahun"),
                        "kategori": {field: row.get(field) for field in category_fields},
                        "nilai": number,
                        "batas": [round(low, 4), round(high, 4)],
                    }
                )

    year_gaps = (
        [year for year in range(years[0], years[-1] + 1) if year not in by_year] if years else []
    )
    incomplete_groups = [
        {
            "tahun": group_key[0],
            "kategori": dict(zip(category_fields, group_key[1:], strict=True)),
            "wilayah": count,
        }
        for group_key, count in sorted(group_region_counts.items())
        if count < len(EXPECTED_REGION_CODES)
    ]
    value_type = dataset.get("value_type")
    satuan_values = sorted({str(row.get("satuan")) for row in rows})
    satuan_issue = (value_type == "percent" and satuan_values != ["PERSEN"]) or (
        value_type == "count" and "PERSEN" in satuan_values
    )

    stored_hash = record.get("sha256")
    hash_matches = stored_hash == sha256_rows(rows) if stored_hash else None

    issues: list[str] = []
    if missing:
        issues.append(f"{missing} nilai kosong")
    if non_numeric:
        issues.append(
            f"{sum(non_numeric.values())} nilai non-numerik (contoh: "
            f"{', '.join(list(non_numeric)[:3])})"
        )
    if zeros:
        issues.append(f"{zeros} nilai nol")
    if negatives:
        issues.append(f"{negatives} nilai negatif")
    if value_type == "percent" and over_100:
        issues.append(
            f"{over_100} nilai >100% (target_estimate={over_100_target}, "
            f"invalid={over_100_invalid})"
        )
    if duplicate_count:
        issues.append(f"{duplicate_count} baris duplikat")
    if outliers:
        issues.append(f"{len(outliers)} outlier IQR dalam grup tahun/kategori")
    if year_gaps:
        issues.append(f"tahun bolong: {year_gaps}")
    if actual_regions != expected_regions:
        missing_regions = sorted(expected_regions - actual_regions)
        extra_regions = sorted(actual_regions - expected_regions)
        issues.append(f"wilayah tidak lengkap (hilang: {missing_regions}, ekstra: {extra_regions})")
    if expected_grid and len(rows) < expected_grid:
        issues.append(f"grid tidak penuh: {len(rows)}/{expected_grid} baris")
    if incomplete_groups:
        issues.append(f"{len(incomplete_groups)} grup tahun/kategori dengan <27 wilayah")
    if record.get("total_data") not in (None, len(rows)):
        issues.append(f"jumlah baris ({len(rows)}) != total_data API ({record.get('total_data')})")
    if satuan_issue:
        issues.append(f"satuan tidak konsisten dengan value_type: {satuan_values}")
    if hash_matches is False:
        issues.append("sha256 file tidak cocok dengan data")
    if any(count > 1 for count in id_counts.values()):
        issues.append("kolom id tidak unik")

    return {
        "key": dataset["key"],
        "title": dataset.get("title"),
        "group": dataset.get("group"),
        "role": dataset.get("role"),
        "value_type": value_type,
        "value_field": value_field,
        "category_fields": category_fields,
        "rows": len(rows),
        "columns": columns,
        "regions": len(actual_regions),
        "region_codes": sorted(actual_regions),
        "missing_regions": sorted(expected_regions - actual_regions),
        "years": years,
        "year_counts": {str(year): by_year[year] for year in years},
        "year_gaps": year_gaps,
        "categories_by_year": {
            str(year): sorted(values) for year, values in sorted(categories_by_year.items())
        },
        "categories": sorted(all_categories),
        "expected_grid": expected_grid,
        "coverage_pct": round(100 * len(rows) / expected_grid, 1) if expected_grid else None,
        "numeric": len(numeric_values),
        "missing": missing,
        "non_numeric": dict(non_numeric),
        "min": min(numeric_values) if numeric_values else None,
        "max": max(numeric_values) if numeric_values else None,
        "median": statistics.median(numeric_values) if numeric_values else None,
        "zeros": zeros,
        "zero_examples": zero_examples,
        "negatives": negatives,
        "negative_examples": negative_examples,
        "over_100": over_100,
        "over_100_target_estimate": over_100_target,
        "over_100_invalid": over_100_invalid,
        "over_100_buckets": dict(over_100_buckets),
        "over_100_examples": over_100_examples,
        "incomplete_groups": incomplete_groups,
        "duplicates": duplicate_count,
        "duplicate_examples": duplicate_examples,
        "outliers": len(outliers),
        "outlier_examples": outliers[:3],
        "satuan": satuan_values,
        "region_name_mismatches": {
            code: sorted(names) for code, names in by_region.items() if len(names) > 1
        },
        "hash_matches": hash_matches,
        "issues": issues,
    }


def format_range(profile: dict[str, Any]) -> str:
    years = profile["years"]
    if not years:
        return "—"
    if len(years) == 1:
        return str(years[0])
    return f"{years[0]}-{years[-1]} ({len(years)})"


def format_value(value: float | None) -> str:
    if value is None:
        return "—"
    if abs(value - round(value)) < 1e-9:
        return f"{round(value):,}".replace(",", ".")
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def render_markdown(profiles: list[dict[str, Any]], generated_at: str) -> str:
    lines = [
        "# Profil Dataset Galura Jabar",
        "",
        f"Dibuat: {generated_at}. Sumber: snapshots `data/raw/` (tidak di-commit).",
        "Metode: nilai dikonversi ke angka; outlier = di luar 1,5 x IQR per grup tahun+kategori; "
        "grid = 27 wilayah x tahun x kategori.",
        "",
        "## Ringkasan",
        "",
        "| Dataset | Baris | Wilayah | Tahun | Kategori | Field nilai | Nol | >100 (T/I) "
        "| Duplikat | Outlier | Satuan |",
        "|---|---:|---:|---|---|---|---:|---:|---:|---:|---|",
    ]
    for profile in profiles:
        categories = ", ".join(profile["category_fields"]) or "—"
        over_100 = (
            f"{profile['over_100']} ({profile['over_100_target_estimate']}/"
            f"{profile['over_100_invalid']})"
            if profile["value_type"] == "percent"
            else "-"
        )
        lines.append(
            "| {key} | {rows} | {regions}/27 | {years} | {categories} | {field} | "
            "{zeros} | {over_100} | {duplicates} | {outliers} | {satuan} |".format(
                key=profile["key"],
                rows=profile["rows"],
                regions=profile["regions"],
                years=format_range(profile),
                categories=categories,
                field=profile["value_field"],
                zeros=profile["zeros"],
                over_100=over_100,
                duplicates=profile["duplicates"],
                outliers=profile["outliers"],
                satuan=", ".join(profile["satuan"]),
            )
        )

    lines.extend(
        [
            "",
            "## Sebaran nilai >100%",
            "",
            "| Dataset | Total | 100-110 | 110-125 | 125-150 | 150-200 | >200 | "
            "Target estimate | Invalid |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for profile in profiles:
        if profile["value_type"] != "percent" or not profile["over_100"]:
            continue
        buckets = profile["over_100_buckets"]
        lines.append(
            f"| {profile['key']} | {profile['over_100']} | "
            f"{buckets.get('100-110', 0)} | {buckets.get('110-125', 0)} | "
            f"{buckets.get('125-150', 0)} | {buckets.get('150-200', 0)} | "
            f"{buckets.get('>200', 0)} | {profile['over_100_target_estimate']} | "
            f"{profile['over_100_invalid']} |"
        )

    lines.extend(["", "## Temuan per dataset", ""])
    for profile in profiles:
        lines.extend(
            [
                f"### {profile['key']}",
                "",
                f"- Nilai: `{profile['value_field']}` "
                f"({profile['value_type']}); rentang "
                f"{format_value(profile['min'])}-{format_value(profile['max'])}; "
                f"median {format_value(profile['median'])}; n={profile['numeric']}.",
                f"- Wilayah: {profile['regions']}/27; tahun: {format_range(profile)}; "
                f"kategori: {len(profile['categories'])}; cakupan grid "
                f"{profile['coverage_pct']}%.",
                "- Masalah: "
                + ("; ".join(profile["issues"]) if profile["issues"] else "tidak ada"),
            ]
        )
        if profile["zero_examples"]:
            examples = ", ".join(
                f"{item['nama_kabupaten_kota']} {item['tahun']}"
                for item in profile["zero_examples"]
            )
            lines.append(f"- Contoh nol: {examples}.")
        if profile["value_type"] == "percent" and profile["over_100_examples"]:
            examples = ", ".join(
                f"{item['nama_kabupaten_kota']} {item['tahun']}={item['nilai']}"
                for item in profile["over_100_examples"]
            )
            lines.append(f"- Contoh >100%: {examples}.")
        if profile["category_fields"]:
            by_year = []
            for year, values in profile["categories_by_year"].items():
                cleaned = [value.split("=", 1)[-1] for value in values]
                by_year.append(f"{year}: {', '.join(cleaned)}")
            lines.append(f"- Kategori per tahun: {'; '.join(by_year)}.")
        if profile["incomplete_groups"]:
            examples = "; ".join(
                f"{item['tahun']} {item['kategori']} = {item['wilayah']} wilayah"
                for item in profile["incomplete_groups"][:3]
            )
            lines.append(f"- Grup tidak lengkap: {examples}.")
        if profile["outlier_examples"]:
            example = profile["outlier_examples"][0]
            lines.append(
                "- Contoh outlier: "
                f"{example['nama_kabupaten_kota']} {example['tahun']} "
                f"= {example['nilai']} (batas {example['batas']})."
            )
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    manifest = yaml.safe_load(args.manifest.read_text(encoding="utf-8"))
    datasets = manifest.get("datasets", [])
    profiles: list[dict[str, Any]] = []
    missing_files: list[str] = []

    for dataset in datasets:
        raw_path = args.raw_dir / f"{dataset['key']}.json"
        if not raw_path.exists():
            missing_files.append(dataset["key"])
            continue
        record = json.loads(raw_path.read_text(encoding="utf-8"))
        profiles.append(
            profile_dataset(
                dataset,
                record,
                max_estimate_pct=get_settings().over_100_estimate_max_pct,
            )
        )

    if missing_files:
        logger.error("Missing raw files: %s", ", ".join(missing_files))
        return 1
    if len(profiles) != 22:
        logger.error("Expected 22 profiles, got %d", len(profiles))
        return 1

    generated_at = datetime.now(UTC).isoformat()
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.write_text(render_markdown(profiles, generated_at), encoding="utf-8")
    args.output_json.write_text(
        json.dumps(
            {"generated_at": generated_at, "datasets": profiles},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    total_rows = sum(profile["rows"] for profile in profiles)
    logger.info(
        "Profiled %d datasets, %d rows; wrote %s and %s",
        len(profiles),
        total_rows,
        args.output_md,
        args.output_json,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
