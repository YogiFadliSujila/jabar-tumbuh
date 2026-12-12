"""Idempotent loading of fetched/normalized data into Postgres.

The schema comes from ``supabase/migrations``; this module never creates tables.
Every dataset load records a ``meta.sync_run`` row and a raw snapshot. Re-running
the same source hash is a no-op (``skipped``) unless ``force=True``.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import Engine, text

from app.db.database import get_engine
from app.ingestion.fetch import FetchResult
from app.ingestion.manifest import Dataset
from app.ingestion.normalize import Observation

logger = logging.getLogger(__name__)

_UPSERT_OBSERVATION = text(
    """
    insert into core.observation (
      dataset_key, region_code, year, category, value, unit, flags, source_row_id
    ) values (
      :dataset_key, :region_code, :year, :category, :value, :unit,
      case when :flags = '' then '{}'::text[] else string_to_array(:flags, ',') end,
      :source_row_id
    )
    on conflict (dataset_key, region_code, year, category) do update set
      value = excluded.value,
      unit = excluded.unit,
      flags = excluded.flags,
      source_row_id = excluded.source_row_id
    """
)
_UPSERT_SEEN = text(
    """
    insert into _seen_observation (region_code, year, category)
    values (:region_code, :year, :category)
    """
)
_DELETE_STALE = text(
    """
    delete from core.observation o
    where o.dataset_key = :dataset_key
      and not exists (
        select 1 from _seen_observation s
        where s.region_code = o.region_code
          and s.year = o.year
          and s.category = o.category
      )
    """
)


@dataclass(frozen=True)
class SyncResult:
    sync_run_id: int
    status: str
    rows_fetched: int
    rows_upserted: int
    source_hash: str


def flags_to_string(flags: tuple[str, ...]) -> str:
    return ",".join(sorted(flags))


def sync_dataset(
    dataset: Dataset,
    fetch_result: FetchResult,
    observations: list[Observation],
    *,
    engine: Engine | None = None,
    force: bool = False,
) -> SyncResult:
    """Load one dataset inside transactions and return the sync-run result."""
    db = engine or get_engine()
    source_hash = fetch_result.source_hash
    rows_fetched = len(fetch_result.rows)
    rows_upserted = len(observations)
    if rows_fetched != rows_upserted:
        raise ValueError(
            f"{dataset.key}: fetched {rows_fetched} rows but normalized "
            f"{rows_upserted}; refusing partial load"
        )
    if fetch_result.dataset.key != dataset.key:
        raise ValueError("Dataset and fetch result do not match")

    with db.begin() as connection:
        sync_run_id = connection.execute(
            text(
                "insert into meta.sync_run (dataset_key, status) "
                "values (:dataset_key, 'running') returning id"
            ),
            {"dataset_key": dataset.key},
        ).scalar_one()
        previous_hash = connection.execute(
            text(
                "select source_hash from raw.snapshot "
                "where dataset_key = :dataset_key "
                "order by fetched_at desc limit 1"
            ),
            {"dataset_key": dataset.key},
        ).scalar_one_or_none()

    if previous_hash == source_hash and not force:
        _finish_run(
            db,
            sync_run_id,
            status="skipped",
            pages_fetched=fetch_result.pages_fetched,
            rows_fetched=rows_fetched,
            rows_upserted=0,
            source_hash=source_hash,
        )
        logger.info("%s: unchanged (hash %s), skipped", dataset.key, source_hash[:12])
        return SyncResult(sync_run_id, "skipped", rows_fetched, 0, source_hash)

    try:
        with db.begin() as connection:
            connection.execute(
                text(
                    "insert into raw.snapshot "
                    "(dataset_key, fetched_at, source_hash, total_rows, payload) "
                    "values (:dataset_key, :fetched_at, :source_hash, :total_rows, "
                    "cast(:payload as jsonb))"
                ),
                {
                    "dataset_key": dataset.key,
                    "fetched_at": fetch_result.fetched_at,
                    "source_hash": source_hash,
                    "total_rows": rows_fetched,
                    "payload": json_payload(fetch_result.rows),
                },
            )
            connection.execute(
                text(
                    "create temporary table _seen_observation "
                    "(region_code int, year smallint, category text) on commit drop"
                )
            )
            params = [
                {
                    "dataset_key": observation.dataset_key,
                    "region_code": observation.region_code,
                    "year": observation.year,
                    "category": observation.category,
                    "value": observation.value,
                    "unit": observation.unit,
                    "flags": flags_to_string(observation.flags),
                    "source_row_id": observation.source_row_id,
                }
                for observation in observations
            ]
            if params:
                connection.execute(_UPSERT_OBSERVATION, params)
                connection.execute(
                    _UPSERT_SEEN,
                    [
                        {
                            "region_code": observation.region_code,
                            "year": observation.year,
                            "category": observation.category,
                        }
                        for observation in observations
                    ],
                )
                connection.execute(_DELETE_STALE, {"dataset_key": dataset.key})
            else:
                connection.execute(
                    text("delete from core.observation where dataset_key = :dataset_key"),
                    {"dataset_key": dataset.key},
                )
            connection.execute(
                text(
                    "update meta.sync_run set finished_at = :finished_at, "
                    "status = 'success', pages_fetched = :pages_fetched, "
                    "rows_fetched = :rows_fetched, rows_upserted = :rows_upserted, "
                    "source_hash = :source_hash where id = :id"
                ),
                {
                    "finished_at": datetime.now(UTC),
                    "pages_fetched": fetch_result.pages_fetched,
                    "rows_fetched": rows_fetched,
                    "rows_upserted": rows_upserted,
                    "source_hash": source_hash,
                    "id": sync_run_id,
                },
            )
    except Exception as exc:
        logger.exception("%s: load failed", dataset.key)
        _finish_run(
            db,
            sync_run_id,
            status="failed",
            pages_fetched=fetch_result.pages_fetched,
            rows_fetched=rows_fetched,
            rows_upserted=0,
            source_hash=source_hash,
            error=str(exc)[:1000],
        )
        raise

    logger.info("%s: upserted %d rows (hash %s)", dataset.key, rows_upserted, source_hash[:12])
    return SyncResult(sync_run_id, "success", rows_fetched, rows_upserted, source_hash)


def _finish_run(
    engine: Engine,
    sync_run_id: int,
    *,
    status: str,
    pages_fetched: int,
    rows_fetched: int,
    rows_upserted: int,
    source_hash: str,
    error: str | None = None,
) -> None:
    with engine.begin() as connection:
        connection.execute(
            text(
                "update meta.sync_run set finished_at = :finished_at, status = :status, "
                "pages_fetched = :pages_fetched, rows_fetched = :rows_fetched, "
                "rows_upserted = :rows_upserted, source_hash = :source_hash, "
                "error = :error where id = :id"
            ),
            {
                "finished_at": datetime.now(UTC),
                "status": status,
                "pages_fetched": pages_fetched,
                "rows_fetched": rows_fetched,
                "rows_upserted": rows_upserted,
                "source_hash": source_hash,
                "error": error,
                "id": sync_run_id,
            },
        )


def json_payload(rows: list[dict[str, Any]]) -> str:
    """Serialize rows for the raw snapshot payload."""
    return json.dumps(rows, ensure_ascii=False)
