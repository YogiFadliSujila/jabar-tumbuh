"""Parity between ``config/datasets.yaml`` and ``meta.dataset``."""

from __future__ import annotations

import os

import pytest
from sqlalchemy import text

from app.core.config import get_settings
from app.db.database import get_engine
from app.ingestion.manifest import load_datasets

DATABASE_AVAILABLE = bool(get_settings().database_url) or bool(os.environ.get("TEST_DATABASE_URL"))
pytestmark = pytest.mark.skipif(
    not DATABASE_AVAILABLE,
    reason="set DATABASE_URL (or TEST_DATABASE_URL) with a migrated database",
)


def test_yaml_matches_meta_dataset() -> None:
    manifest = {dataset.key: dataset for dataset in load_datasets()}
    with get_engine().connect() as connection:
        rows = connection.execute(
            text(
                "select key, seq, title, grp, role, value_type, direction, unit, "
                "api_url, page_url, value_field, category_field, schema_verified "
                "from meta.dataset order by seq"
            )
        ).mappings()
        catalog = {row["key"]: dict(row) for row in rows}

    assert len(catalog) == 22
    assert set(catalog) == set(manifest)
    for key, dataset in manifest.items():
        row = catalog[key]
        assert row["seq"] == dataset.seq, key
        assert row["title"] == dataset.title, key
        assert row["grp"] == dataset.group, key
        assert row["role"] == dataset.role, key
        assert row["value_type"] == dataset.value_type, key
        assert row["direction"] == dataset.direction, key
        assert row["unit"] == dataset.unit, key
        assert row["api_url"] == dataset.api_url, key
        assert row["page_url"] == dataset.page_url, key
        assert row["value_field"] == dataset.value_field, key
        assert row["category_field"] == dataset.category_field, key
        assert row["schema_verified"] is dataset.schema_verified, key
