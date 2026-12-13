"""Integration test for the loader; skipped unless a test database is provided."""

import os
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text

from app.ingestion.fetch import fetch_dataset
from app.ingestion.load import sync_dataset
from app.ingestion.manifest import load_datasets, load_regions
from app.ingestion.normalize import normalize_dataset

FIXTURES = Path(__file__).parent / "fixtures"
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")
REQUIRE_DB_TESTS = os.environ.get("REQUIRE_DB_TESTS") == "1"
pytestmark = pytest.mark.skipif(
    not TEST_DATABASE_URL and not REQUIRE_DB_TESTS,
    reason="set TEST_DATABASE_URL to a migrated test database",
)


def test_sync_is_idempotent_against_postgres() -> None:
    engine = create_engine(TEST_DATABASE_URL)
    with engine.begin() as connection:
        if connection.execute(text("select to_regclass('meta.dataset')")).scalar() is None:
            pytest.skip("test database is not migrated")
        connection.execute(text("delete from core.observation where dataset_key = 'stunting_pct'"))
        connection.execute(text("delete from raw.snapshot where dataset_key = 'stunting_pct'"))

    dataset = next(item for item in load_datasets() if item.key == "stunting_pct")
    fetch_result = fetch_dataset(dataset, raw_dir=FIXTURES)
    observations = normalize_dataset(dataset, fetch_result.rows, regions=load_regions())

    first = sync_dataset(dataset, fetch_result, observations, engine=engine)
    second = sync_dataset(dataset, fetch_result, observations, engine=engine)

    assert first.status == "success"
    assert second.status == "skipped"
    with engine.begin() as connection:
        count = connection.execute(
            text("select count(*) from core.observation where dataset_key = 'stunting_pct'")
        ).scalar_one()
    assert count == len(observations)

    with engine.begin() as connection:
        connection.execute(text("delete from core.observation where dataset_key = 'stunting_pct'"))
        connection.execute(text("delete from raw.snapshot where dataset_key = 'stunting_pct'"))
