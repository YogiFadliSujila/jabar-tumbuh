"""Backfill denominator_volatility using the median-of-region rule.

Usage:
    ALLOW_DENOMINATOR_BACKFILL=1 python scripts/backfill_denominator_flags.py
    ... --dry-run
"""

from __future__ import annotations

import argparse
import os
import statistics
import sys
from pathlib import Path

from sqlalchemy import create_engine, text

BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND))
from app.core.config import get_settings  # noqa: E402
from app.ingestion.quality import (  # noqa: E402
    BAD_DENOMINATOR,
    DENOMINATOR_VOLATILITY,
    classify_denominator,
    classify_denominator_median,
)

DATASETS = ("balita_ditimbang_count", "ibu_hamil_count", "bayi_lahir_count")
UPDATE_FLAGS_SQL = "update core.observation set flags = :flags where id = :id"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if os.environ.get("ALLOW_DENOMINATOR_BACKFILL") != "1" and not args.dry_run:
        raise SystemExit("set ALLOW_DENOMINATOR_BACKFILL=1 (or use --dry-run)")
    settings = get_settings()
    dsn = os.environ.get("DATABASE_URL") or settings.database_url
    if not dsn:
        raise SystemExit("DATABASE_URL is required")
    engine = create_engine(dsn)
    changes: list[tuple[str, int, int, list[str]]] = []
    with engine.begin() as connection:
        for dataset in DATASETS:
            rows = connection.execute(
                text(
                    "select id, region_code, year, value::float8 value, flags "
                    "from core.observation where dataset_key = :dataset and category = '' "
                    "order by region_code, year"
                ),
                {"dataset": dataset},
            ).mappings()
            by_region: dict[int, list[dict]] = {}
            for row in rows:
                by_region.setdefault(row["region_code"], []).append(dict(row))
            for region_rows in by_region.values():
                positive = []
                for row in region_rows:
                    value = row["value"]
                    if value and value > 0:
                        positive.append(value)
                median = statistics.median(positive) if positive else None
                for row in region_rows:
                    flags = []
                    for flag in row["flags"] or []:
                        if flag != DENOMINATOR_VOLATILITY:
                            flags.append(flag)
                    if (
                        classify_denominator(
                            row["value"],
                            median,
                            min_ratio=settings.bad_denominator_min_ratio,
                            min_absolute=(
                                settings.bad_denominator_min_balita_ditimbang
                                if dataset == "balita_ditimbang_count"
                                else None
                            ),
                        )
                        == BAD_DENOMINATOR
                        and BAD_DENOMINATOR not in flags
                    ):
                        flags.append(BAD_DENOMINATOR)
                    if (
                        classify_denominator_median(
                            row["value"],
                            median,
                            min_ratio=settings.denominator_volatility_min_ratio,
                            max_ratio=settings.denominator_volatility_max_ratio,
                        )
                        == DENOMINATOR_VOLATILITY
                        and DENOMINATOR_VOLATILITY not in flags
                    ):
                        flags.append(DENOMINATOR_VOLATILITY)
                    new_flags = sorted(set(flags))
                    old_flags = sorted(set(row["flags"] or []))
                    if new_flags != old_flags:
                        change = (dataset, row["region_code"], row["year"], new_flags)
                        changes.append(change)
                        if not args.dry_run:
                            connection.execute(
                                text(UPDATE_FLAGS_SQL),
                                {"flags": new_flags, "id": row["id"]},
                            )
    print(f"{'would change' if args.dry_run else 'changed'} {len(changes)} rows")
    for dataset, region, year, flags in changes[:50]:
        print(dataset, region, year, flags)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
