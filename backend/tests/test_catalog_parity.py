"""Parity between ``config/datasets.yaml`` and ``meta.dataset``."""

from __future__ import annotations

import os

import pytest
from sqlalchemy import create_engine, text

from app.core.config import get_settings
from app.ingestion.manifest import load_datasets

DATABASE_URL = os.environ.get("TEST_DATABASE_URL") or get_settings().database_url
REQUIRE_DB_TESTS = os.environ.get("REQUIRE_DB_TESTS") == "1"
pytestmark = pytest.mark.skipif(
    not DATABASE_URL and not REQUIRE_DB_TESTS,
    reason="set DATABASE_URL (or TEST_DATABASE_URL) with a migrated database",
)


def test_yaml_matches_meta_dataset() -> None:
    manifest = {dataset.key: dataset for dataset in load_datasets()}
    engine = create_engine(DATABASE_URL)
    with engine.connect() as connection:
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


def test_derived_registry_rls_and_no_public_grants() -> None:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as connection:
        assert connection.execute(
            text(
                "select relrowsecurity from pg_class where oid = 'meta.derived_indicator'::regclass"
            )
        ).scalar_one()
        roles = {row[0] for row in connection.execute(text("select rolname from pg_roles")).all()}
        for role in ("anon", "authenticated"):
            if role not in roles:
                continue
            assert not connection.execute(
                text("select has_schema_privilege(:role, 'meta', 'usage')"), {"role": role}
            ).scalar_one()
            assert not connection.execute(
                text("select has_schema_privilege(:role, 'mart', 'usage')"), {"role": role}
            ).scalar_one()
            assert not connection.execute(
                text("select has_table_privilege(:role, 'meta.derived_indicator', 'select')"),
                {"role": role},
            ).scalar_one()
            assert not connection.execute(
                text("select has_table_privilege(:role, 'mart.v_sanitasi_gap_pct', 'select')"),
                {"role": role},
            ).scalar_one()
