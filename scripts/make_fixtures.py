#!/usr/bin/env python
"""Create small, representative fixtures (max 30 rows) for each dataset.

Fixtures keep the raw columns and include quality examples (zero, >100%,
decimal comma), one row per category, and one row per year where possible.
They are committed so tests do not depend on ``data/raw``.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
logger = logging.getLogger("make_fixtures")
MAX_ROWS = 30


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "config" / "datasets.yaml")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "backend" / "tests" / "fixtures",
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


def select_rows(dataset: dict[str, Any], rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    value_field = dataset["value_field"]
    category_field = dataset.get("category_field")
    selected: list[dict[str, Any]] = []
    selected_ids: set[Any] = set()

    def add(row: dict[str, Any]) -> None:
        row_id = row.get("id", id(row))
        if row_id in selected_ids or len(selected) >= MAX_ROWS:
            return
        selected_ids.add(row_id)
        selected.append(row)

    quality = 0
    for row in rows:
        number = to_number(row.get(value_field))
        text = row.get(value_field)
        suspicious = (
            number == 0
            or (isinstance(text, str) and "," in text)
            or (dataset.get("value_type") == "percent" and number is not None and number > 100)
            or (
                dataset["key"] == "balita_ditimbang_count" and number is not None and number < 1_000
            )
        )
        if suspicious and quality < 8:
            add(row)
            quality += 1

    if category_field:
        seen_categories: set[Any] = set()
        for row in rows:
            category = row.get(category_field)
            if category not in seen_categories:
                seen_categories.add(category)
                add(row)

    seen_years: set[int] = set()
    for row in rows:
        year = int(row["tahun"])
        if year not in seen_years:
            seen_years.add(year)
            add(row)

    seen_groups: set[tuple[Any, ...]] = set()
    for row in rows:
        key = (int(row["tahun"]), row.get(category_field))
        if key not in seen_groups:
            seen_groups.add(key)
            add(row)

    for row in rows:
        add(row)

    return sorted(selected, key=lambda row: int(row.get("id", 0)))


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    manifest = yaml.safe_load(args.manifest.read_text(encoding="utf-8"))
    args.output_dir.mkdir(parents=True, exist_ok=True)

    for dataset in manifest["datasets"]:
        raw = json.loads((args.raw_dir / f"{dataset['key']}.json").read_text(encoding="utf-8"))
        rows = select_rows(dataset, raw["data"])
        fixture = {
            "dataset_key": dataset["key"],
            "title": dataset.get("title"),
            "api_url": dataset["api_url"],
            "columns": raw["columns"],
            "metadata_filter": raw.get("metadata_filter", []),
            "source_row_count": raw.get("row_count"),
            "fixture_row_count": len(rows),
            "selection": "quality examples, one per category/year, fill up to 30",
            "data": rows,
        }
        output = args.output_dir / f"{dataset['key']}.json"
        output.write_text(
            json.dumps(fixture, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        logger.info("%s: %d rows -> %s", dataset["key"], len(rows), output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
