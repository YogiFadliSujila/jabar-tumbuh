"""CLI: fetch → normalize → load for one or all datasets.

Local/CI only. Render never runs this module (ADR-008). Examples:
    python -m app.ingestion.run --all --from-raw --dry-run
    python -m app.ingestion.run --dataset stunting_pct
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Any

from app.core.config import get_settings
from app.ingestion.fetch import fetch_dataset
from app.ingestion.load import sync_dataset
from app.ingestion.manifest import Dataset, Regions, load_datasets, load_regions
from app.ingestion.normalize import normalize_dataset

logger = logging.getLogger("ingestion.run")
ROOT = Path(__file__).resolve().parents[3]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true", help="process every dataset")
    group.add_argument("--dataset", help="dataset key, e.g. stunting_pct")
    parser.add_argument(
        "--from-raw",
        action="store_true",
        help="read data/raw/<key>.json instead of calling Galura",
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=ROOT / "data" / "raw",
        help="raw snapshot directory (default: data/raw)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="fetch+normalize but do not write to the database",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="load even if the source hash is unchanged",
    )
    return parser.parse_args(argv)


def select_datasets(
    datasets: list[Dataset], *, all_datasets: bool, key: str | None
) -> list[Dataset]:
    if all_datasets:
        return datasets
    selected = [dataset for dataset in datasets if dataset.key == key]
    if not selected:
        raise ValueError(f"Unknown dataset key: {key}")
    return selected


def _log_flags(observations: list[Any]) -> None:
    counts: dict[str, int] = {}
    for observation in observations:
        for flag in observation.flags:
            counts[flag] = counts.get(flag, 0) + 1
    logger.info("flags: %s", counts or "none")


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    settings = get_settings()
    if settings.app_env == "production" and not settings.sync_enabled:
        logger.error("Sync is disabled in production (ADR-008); run it outside Render.")
        return 2

    datasets = load_datasets()
    regions: Regions = load_regions()
    try:
        selected = select_datasets(
            datasets,
            all_datasets=args.all,
            key=args.dataset,
        )
    except ValueError as exc:
        logger.error("%s", exc)
        return 2

    failures = 0
    for dataset in selected:
        try:
            fetch_result = fetch_dataset(
                dataset,
                raw_dir=args.raw_dir if args.from_raw else None,
            )
            observations = normalize_dataset(dataset, fetch_result.rows, regions=regions)
            logger.info(
                "%s: %d rows, hash=%s",
                dataset.key,
                len(observations),
                fetch_result.source_hash[:12],
            )
            _log_flags(observations)
            if args.dry_run:
                continue
            outcome = sync_dataset(
                dataset,
                fetch_result,
                observations,
                force=args.force,
            )
            logger.info(
                "%s: %s, rows_upserted=%d, sync_run=%d",
                dataset.key,
                outcome.status,
                outcome.rows_upserted,
                outcome.sync_run_id,
            )
        except Exception as exc:
            failures += 1
            logger.exception("%s: failed: %s", dataset.key, exc)

    if failures:
        logger.error("%d dataset(s) failed", failures)
        return 1
    logger.info("Done: %d dataset(s)", len(selected))
    return 0


if __name__ == "__main__":
    sys.exit(main())
