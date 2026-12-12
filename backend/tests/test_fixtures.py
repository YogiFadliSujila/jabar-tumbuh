"""Shape tests for the committed per-dataset fixtures."""

import json
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"
EXPECTED_KEYS = {
    "stunting_pct",
    "stunting_count",
    "gizi_buruk_by_category",
    "underweight_bbu_count",
    "ibu_hamil_count",
    "persalinan_fasyankes_pct",
    "tablet_fe_by_type",
    "anc_visit_pct",
    "komplikasi_ibu_hamil_est",
    "asi_eksklusif_pct",
    "bblr_pct",
    "asi_eksklusif_count",
    "bayi_lahir_count",
    "imd_pct",
    "diare_balita_count",
    "sanitasi_layak_pct",
    "puskesmas_count",
    "posyandu_aktif_count",
    "bidan_count",
    "nakes_gizi_count",
    "posyandu_count",
    "balita_ditimbang_count",
}


def test_all_fixtures_exist_and_are_small() -> None:
    fixture_files = sorted(FIXTURES.glob("*.json"))
    keys = {path.stem for path in fixture_files}

    assert keys == EXPECTED_KEYS
    for path in fixture_files:
        fixture = json.loads(path.read_text(encoding="utf-8"))
        assert fixture["dataset_key"] == path.stem
        assert fixture["columns"]
        assert 1 <= len(fixture["data"]) <= 30
        assert all(column in fixture["data"][0] for column in fixture["columns"])
