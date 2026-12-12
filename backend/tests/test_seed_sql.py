"""Checks for the generated seed migration."""

import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "supabase" / "migrations" / "0002_seed_catalog.sql"


def test_seed_migration_is_fresh() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "generate_seed_sql.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_seed_migration_covers_all_datasets_and_regions() -> None:
    text = SQL.read_text(encoding="utf-8")
    manifest = yaml.safe_load((ROOT / "config" / "datasets.yaml").read_text(encoding="utf-8"))
    regions = yaml.safe_load((ROOT / "config" / "regions.yaml").read_text(encoding="utf-8"))

    assert len(manifest["datasets"]) == 22
    assert len(regions["regions"]) == 27
    for dataset in manifest["datasets"]:
        assert f"'{dataset['key']}'" in text
    for region in regions["regions"]:
        assert f"({region['kode']}, 32," in text
    assert text.count("on conflict") == 2
    assert "false" not in text
