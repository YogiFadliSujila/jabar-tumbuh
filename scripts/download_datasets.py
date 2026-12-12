#!/usr/bin/env python
"""Download every Galura dataset into ``data/raw`` (git-ignored).

Usage (from the repository root, with the backend venv active):
    python scripts/download_datasets.py --force
    python scripts/download_datasets.py --key stunting_pct --force

Each file stores the rows, dataset metadata, pagination summary, fetch time,
and a SHA-256 of the canonical row payload so changes between runs are visible.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.ingestion.galura import GaluraClient, GaluraError  # noqa: E402

logger = logging.getLogger("download_datasets")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=ROOT / "config" / "datasets.yaml",
        help="dataset manifest (default: config/datasets.yaml)",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=ROOT / "data" / "raw",
        help="output directory (default: data/raw)",
    )
    parser.add_argument(
        "--key",
        action="append",
        dest="keys",
        help="limit to a dataset key; repeat for more than one",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite existing raw files",
    )
    parser.add_argument("--per-page", type=int, default=100, help="page size (default: 100)")
    parser.add_argument(
        "--min-interval",
        type=float,
        default=0.5,
        help="seconds between requests (default: 0.5)",
    )
    parser.add_argument("--timeout", type=float, default=30.0, help="request timeout in seconds")
    return parser.parse_args(argv)


def load_datasets(path: Path) -> list[dict[str, Any]]:
    manifest = yaml.safe_load(path.read_text(encoding="utf-8"))
    datasets = manifest.get("datasets") if isinstance(manifest, dict) else None
    if not isinstance(datasets, list) or not datasets:
        raise ValueError(f"No datasets found in {path}")
    return datasets


def sha256_rows(rows: list[dict[str, Any]]) -> str:
    canonical = json.dumps(
        rows,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def download_one(
    client: GaluraClient,
    dataset: dict[str, Any],
    data_dir: Path,
    *,
    force: bool,
) -> dict[str, Any]:
    key = dataset["key"]
    output = data_dir / f"{key}.json"
    if output.exists() and not force:
        logger.info("%s: skip existing %s", key, output)
        return {
            "dataset_key": key,
            "status": "skipped",
            "file": str(output),
        }

    result = client.fetch_dataset(dataset["api_url"])
    rows = result["data"]
    fetched_at = datetime.now(UTC).isoformat()
    record = {
        "dataset_key": key,
        "title": dataset.get("title"),
        "api_url": dataset["api_url"],
        "fetched_at": fetched_at,
        "row_count": len(rows),
        "total_data": int(result["pagination"]["total_data"]),
        "sha256": sha256_rows(rows),
        "pagination": result["pagination"],
        "columns": result["metadata"],
        "metadata_filter": result["metadata_filter"],
        "data": rows,
    }
    write_json_atomic(output, record)
    logger.info(
        "%s: %d rows, sha256=%s",
        key,
        len(rows),
        record["sha256"][:12],
    )
    return {
        "dataset_key": key,
        "status": "downloaded",
        "file": str(output),
        "row_count": len(rows),
        "sha256": record["sha256"],
        "fetched_at": fetched_at,
    }


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    datasets = load_datasets(args.manifest)

    known = {dataset["key"] for dataset in datasets}
    unknown = sorted(set(args.keys or []) - known)
    if unknown:
        logger.error("Unknown dataset key(s): %s", ", ".join(unknown))
        return 2

    selected = [d for d in datasets if not args.keys or d["key"] in args.keys]
    args.data_dir.mkdir(parents=True, exist_ok=True)
    client = GaluraClient(
        per_page=args.per_page,
        min_interval_seconds=args.min_interval,
        timeout_seconds=args.timeout,
    )

    summaries: list[dict[str, Any]] = []
    failures = 0
    for dataset in selected:
        try:
            summaries.append(download_one(client, dataset, args.data_dir, force=args.force))
        except (GaluraError, OSError, ValueError) as exc:
            failures += 1
            logger.error("%s: %s", dataset["key"], exc)
            summaries.append(
                {
                    "dataset_key": dataset["key"],
                    "status": "failed",
                    "error": str(exc),
                    "fetched_at": datetime.now(UTC).isoformat(),
                }
            )

    write_json_atomic(
        args.data_dir / "_manifest.json",
        {
            "generated_at": datetime.now(UTC).isoformat(),
            "source": "Galura Jabar (Pemerintah Provinsi Jawa Barat)",
            "datasets": summaries,
        },
    )
    logger.info("Done: %d downloaded/skipped, %d failed", len(summaries) - failures, failures)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
