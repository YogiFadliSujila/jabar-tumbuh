"""Tests for offline fetch and manifest loading."""

from pathlib import Path

from app.ingestion.fetch import fetch_dataset, hash_rows
from app.ingestion.manifest import load_datasets, load_regions

FIXTURES = Path(__file__).parent / "fixtures"


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def fetch_dataset(self, api_url: str) -> dict:
        self.calls.append(api_url)
        return {
            "data": [{"id": 1, "tahun": 2024}],
            "pagination": {"total_page": 2, "total_data": 1},
            "metadata": ["id", "tahun"],
            "metadata_filter": [],
        }


def test_manifest_has_22_datasets_and_27_regions() -> None:
    datasets = load_datasets()
    regions = load_regions()

    assert len(datasets) == 22
    assert len(regions.regions) == 27
    assert regions.province_kode == 32
    assert all(dataset.schema_verified for dataset in datasets)
    assert all(dataset.value_field for dataset in datasets)


def test_fetch_from_raw_fixture() -> None:
    dataset = next(ds for ds in load_datasets() if ds.key == "stunting_pct")

    result = fetch_dataset(dataset, raw_dir=FIXTURES)

    assert len(result.rows) == 30
    assert len(result.source_hash) == 64
    assert result.total_data == 30
    assert result.metadata
    assert result.dataset.key == "stunting_pct"


def test_fetch_live_uses_client() -> None:
    dataset = next(ds for ds in load_datasets() if ds.key == "stunting_pct")
    client = FakeClient()

    result = fetch_dataset(dataset, client=client)

    assert client.calls == [dataset.api_url]
    assert result.rows == [{"id": 1, "tahun": 2024}]
    assert result.pages_fetched == 2
    assert result.total_data == 1


def test_hash_is_order_insensitive_but_content_sensitive() -> None:
    left = [{"a": 1, "b": 2}]
    right = [{"b": 2, "a": 1}]
    other = [{"a": 1, "b": 3}]

    assert hash_rows(left) == hash_rows(right)
    assert hash_rows(left) != hash_rows(other)
