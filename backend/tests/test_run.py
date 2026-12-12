"""Tests for the ingestion CLI (offline and dry-run)."""

from pathlib import Path
from types import SimpleNamespace

from app.ingestion import run
from app.ingestion.manifest import load_datasets

FIXTURES = Path(__file__).parent / "fixtures"


def test_select_datasets() -> None:
    datasets = load_datasets()

    assert len(run.select_datasets(datasets, all_datasets=True, key=None)) == 22
    selected = run.select_datasets(datasets, all_datasets=False, key="stunting_pct")
    assert [dataset.key for dataset in selected] == ["stunting_pct"]


def test_offline_dry_run_succeeds() -> None:
    code = run.main(
        [
            "--dataset",
            "stunting_pct",
            "--from-raw",
            "--dry-run",
            "--raw-dir",
            str(FIXTURES),
        ]
    )

    assert code == 0


def test_unknown_dataset_returns_2() -> None:
    assert run.main(["--dataset", "tidak_ada", "--from-raw", "--dry-run"]) == 2


def test_production_guard_blocks_sync(monkeypatch) -> None:
    monkeypatch.setattr(
        run,
        "get_settings",
        lambda: SimpleNamespace(app_env="production", sync_enabled=False),
    )

    assert run.main(["--dataset", "stunting_pct", "--from-raw", "--dry-run"]) == 2
