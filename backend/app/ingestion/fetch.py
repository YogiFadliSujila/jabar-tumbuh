"""Fetch Galura data live or from a local raw snapshot.

Live fetching is only for local/CI jobs; Render never calls this module
(ADR-008). ``raw_dir`` keeps development and tests offline.
"""

from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.ingestion.galura import GaluraClient
from app.ingestion.manifest import Dataset

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class FetchResult:
    dataset: Dataset
    rows: list[dict[str, Any]]
    source_hash: str
    fetched_at: datetime
    pages_fetched: int
    total_data: int
    metadata: list[str]
    metadata_filter: list[dict[str, Any]]


def hash_rows(rows: list[dict[str, Any]]) -> str:
    """Return a canonical SHA-256 of the row payload."""
    canonical = json.dumps(
        rows,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def fetch_dataset(
    dataset: Dataset,
    *,
    client: GaluraClient | None = None,
    raw_dir: Path | None = None,
) -> FetchResult:
    """Fetch one dataset, either live or from ``data/raw/<key>.json``."""
    if raw_dir is not None:
        path = raw_dir / f"{dataset.key}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        rows = record["data"]
        source_hash = hash_rows(rows)
        expected_hash = record.get("sha256")
        if expected_hash and expected_hash != source_hash:
            raise ValueError(f"Hash mismatch for raw snapshot {path}")
        return FetchResult(
            dataset=dataset,
            rows=rows,
            source_hash=source_hash,
            fetched_at=datetime.now(UTC),
            pages_fetched=int(record.get("pagination", {}).get("total_page", 1)),
            total_data=int(record.get("total_data", len(rows))),
            metadata=record.get("columns", []),
            metadata_filter=record.get("metadata_filter", []),
        )

    logger.info("Fetching %s from Galura", dataset.key)
    result = (client or GaluraClient()).fetch_dataset(dataset.api_url)
    rows = result["data"]
    return FetchResult(
        dataset=dataset,
        rows=rows,
        source_hash=hash_rows(rows),
        fetched_at=datetime.now(UTC),
        pages_fetched=int(result["pagination"]["total_page"]),
        total_data=int(result["pagination"]["total_data"]),
        metadata=result.get("metadata", []),
        metadata_filter=result.get("metadata_filter", []),
    )
