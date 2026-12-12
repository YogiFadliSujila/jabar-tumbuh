"""Unit tests for the idempotent loader (no live DB required)."""

from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any

import pytest

from app.ingestion.fetch import FetchResult
from app.ingestion.load import flags_to_string, sync_dataset
from app.ingestion.manifest import load_datasets
from app.ingestion.normalize import Observation


class FakeResult:
    def __init__(self, value: Any = None) -> None:
        self._value = value

    def scalar_one(self) -> Any:
        return self._value

    def scalar_one_or_none(self) -> Any:
        return self._value


class FakeConnection:
    def __init__(self, previous_hash: str | None) -> None:
        self.previous_hash = previous_hash
        self.statements: list[str] = []

    def execute(self, statement: Any, params: Any = None) -> FakeResult:
        sql = str(statement)
        self.statements.append(sql)
        if "insert into meta.sync_run" in sql:
            return FakeResult(99)
        if "select source_hash" in sql:
            return FakeResult(self.previous_hash)
        return FakeResult()


class FakeEngine:
    def __init__(self, previous_hash: str | None = None) -> None:
        self.connection = FakeConnection(previous_hash)

    @contextmanager
    def begin(self):
        yield self.connection


def make_result(dataset_key: str, rows: list[dict[str, Any]]) -> FetchResult:
    dataset = next(item for item in load_datasets() if item.key == dataset_key)
    return FetchResult(
        dataset=dataset,
        rows=rows,
        source_hash="a" * 64,
        fetched_at=datetime.now(UTC),
        pages_fetched=3,
        total_data=len(rows),
        metadata=["id"],
        metadata_filter=[],
    )


def make_observation(dataset_key: str, value: float = 5.0) -> Observation:
    return Observation(
        dataset_key=dataset_key,
        region_code=3201,
        year=2024,
        category="",
        value=value,
        unit="persen",
        flags=("suspect_zero",),
        source_row_id=1,
    )


def test_flags_are_sorted_and_joined() -> None:
    assert flags_to_string(()) == ""
    assert flags_to_string(("suspect_zero", "bad_denominator")) == ("bad_denominator,suspect_zero")


def test_partial_load_is_rejected() -> None:
    result = make_result("stunting_pct", [{"id": 1}])

    with pytest.raises(ValueError, match="refusing partial load"):
        sync_dataset(
            result.dataset,
            result,
            [],
            engine=FakeEngine(),
        )


def test_unchanged_hash_is_skipped() -> None:
    result = make_result("stunting_pct", [{"id": 1}])
    engine = FakeEngine(previous_hash=result.source_hash)

    outcome = sync_dataset(
        result.dataset,
        result,
        [make_observation("stunting_pct")],
        engine=engine,
    )

    assert outcome.status == "skipped"
    assert outcome.rows_upserted == 0
    assert any("update meta.sync_run" in sql for sql in engine.connection.statements)


def test_changed_hash_is_upserted() -> None:
    result = make_result("stunting_pct", [{"id": 1}])
    engine = FakeEngine(previous_hash="b" * 64)

    outcome = sync_dataset(
        result.dataset,
        result,
        [make_observation("stunting_pct")],
        engine=engine,
    )

    assert outcome.status == "success"
    assert outcome.rows_upserted == 1
    statements = engine.connection.statements
    assert any("insert into raw.snapshot" in sql for sql in statements)
    assert any("insert into core.observation" in sql for sql in statements)
    assert any("_seen_observation" in sql for sql in statements)
