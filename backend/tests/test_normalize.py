"""Tests for strict normalization and quality flags."""

import json
from pathlib import Path

import pytest

from app.ingestion.manifest import Dataset, load_datasets, load_regions
from app.ingestion.normalize import (
    NormalizationError,
    denominator_flags,
    normalize_dataset,
    parse_number,
)

FIXTURES = Path(__file__).parent / "fixtures"
ROW = {"id": 1}


def dataset(key: str) -> Dataset:
    return next(item for item in load_datasets() if item.key == key)


def test_percent_and_count_disambiguate_comma() -> None:
    percent = dataset("stunting_pct")
    count = dataset("stunting_count")

    assert parse_number("1,234", value_type="percent", dataset=percent, row=ROW) == 1.234
    assert parse_number("1,234", value_type="count", dataset=count, row=ROW) == 1234
    assert parse_number("1.234", value_type="percent", dataset=percent, row=ROW) == 1.234
    assert parse_number("1.234", value_type="count", dataset=count, row=ROW) == 1234


def test_mixed_separators_follow_last_separator() -> None:
    percent = dataset("stunting_pct")
    count = dataset("stunting_count")

    assert parse_number("1.234,56", value_type="percent", dataset=percent, row=ROW) == 1234.56
    assert parse_number("1,234.56", value_type="percent", dataset=percent, row=ROW) == 1234.56
    with pytest.raises(NormalizationError, match="ambiguous"):
        parse_number("1.234,56", value_type="count", dataset=count, row=ROW)
    with pytest.raises(NormalizationError, match="ambiguous"):
        parse_number("1,234.56", value_type="count", dataset=count, row=ROW)


def test_unparseable_and_ambiguous_values_fail_hard() -> None:
    count = dataset("stunting_count")

    with pytest.raises(NormalizationError, match="missing"):
        parse_number(None, value_type="count", dataset=count, row=ROW)
    with pytest.raises(NormalizationError, match="empty"):
        parse_number("  ", value_type="count", dataset=count, row=ROW)
    with pytest.raises(NormalizationError, match="invalid"):
        parse_number("abc", value_type="count", dataset=count, row=ROW)
    with pytest.raises(NormalizationError, match="non-integer"):
        parse_number(1.5, value_type="count", dataset=count, row=ROW)
    with pytest.raises(NormalizationError, match="ambiguous"):
        parse_number("1,5", value_type="count", dataset=count, row=ROW)


def test_count_float_thousands_is_repaired_and_flagged() -> None:
    count = dataset("stunting_count")
    underweight = dataset("underweight_bbu_count")

    assert parse_number(14.962, value_type="count", dataset=count, row=ROW) == 14_962
    observations = normalize_dataset(
        underweight,
        [
            {
                "id": 1,
                "kode_kabupaten_kota": 3201,
                "tahun": 2024,
                "jumlah_balita": 14.962,
            }
        ],
        regions=load_regions(),
    )
    assert observations[0].value == 14_962
    assert "number_format_repaired" in observations[0].flags


def test_normalize_percent_uses_manifest_unit_not_api_satuan() -> None:
    persalinan = dataset("persalinan_fasyankes_pct")
    rows = json.loads((FIXTURES / "persalinan_fasyankes_pct.json").read_text(encoding="utf-8"))[
        "data"
    ]

    observations = normalize_dataset(persalinan, rows, regions=load_regions())

    assert observations
    assert {observation.unit for observation in observations} == {"persen"}
    assert all(observation.value > 0 for observation in observations)
    assert any("over_100_target_estimate" in observation.flags for observation in observations)


def test_normalize_stunting_zeros_are_flagged() -> None:
    stunting = dataset("stunting_pct")
    rows = json.loads((FIXTURES / "stunting_pct.json").read_text(encoding="utf-8"))["data"]

    observations = normalize_dataset(stunting, rows, regions=load_regions())

    zeros = [item for item in observations if item.value == 0]
    assert len(zeros) == 2
    assert all("suspect_zero" in item.flags for item in zeros)
    assert all(item.unit == "persen" for item in observations)


def test_ceiling_100_is_flagged_only_in_configured_years() -> None:
    sanitasi = dataset("sanitasi_layak_pct")
    rows = [
        {"id": 1, "kode_kabupaten_kota": 3201, "tahun": 2024, "persentase_sanitasi_layak": 100},
        {"id": 2, "kode_kabupaten_kota": 3201, "tahun": 2025, "persentase_sanitasi_layak": 100},
        {"id": 3, "kode_kabupaten_kota": 3202, "tahun": 2025, "persentase_sanitasi_layak": 99.5},
    ]

    observations = normalize_dataset(sanitasi, rows, regions=load_regions())
    flags = {(item.region_code, item.year): item.flags for item in observations}

    assert "ceiling_100" not in flags[(3201, 2024)]
    assert "ceiling_100" in flags[(3201, 2025)]
    assert "ceiling_100" not in flags[(3202, 2025)]


def test_automatic_ceiling_detection_flags_and_warns(caplog) -> None:
    sanitasi = dataset("sanitasi_layak_pct")
    regions = load_regions().regions
    rows = [
        {
            "id": index,
            "kode_kabupaten_kota": region.kode,
            "tahun": 2024,
            "persentase_sanitasi_layak": 100,
        }
        for index, region in enumerate(regions, start=1)
    ]

    with caplog.at_level("WARNING"):
        observations = normalize_dataset(sanitasi, rows, regions=load_regions())

    assert len(observations) == 27
    assert all("ceiling_100" in observation.flags for observation in observations)
    assert "diduga ceiling_100" in caplog.text


def test_normalize_denominator_flags_and_propagation() -> None:
    balita = dataset("balita_ditimbang_count")
    rows = [
        {"id": 1, "kode_kabupaten_kota": 3201, "tahun": 2020, "jumlah_balita": 100_000},
        {"id": 2, "kode_kabupaten_kota": 3201, "tahun": 2021, "jumlah_balita": 62},
        {"id": 3, "kode_kabupaten_kota": 3201, "tahun": 2022, "jumlah_balita": 90_000},
    ]

    observations = normalize_dataset(balita, rows, regions=load_regions())
    flags = {item.year: item.flags for item in observations}

    assert "bad_denominator" in flags[2021]
    assert "denominator_volatility" in flags[2021]
    assert "denominator_volatility" in flags[2022]
    assert denominator_flags(observations)[(3201, 2021)] == (
        "bad_denominator",
        "denominator_volatility",
    )


def test_unknown_region_duplicate_and_missing_category_fail() -> None:
    stunting = dataset("stunting_pct")
    regions = load_regions()
    base = {
        "id": 1,
        "kode_kabupaten_kota": 3201,
        "tahun": 2024,
        "persentase_balita_stunting": "5.0",
    }

    with pytest.raises(NormalizationError, match="unknown region"):
        normalize_dataset(
            stunting,
            [{**base, "kode_kabupaten_kota": 9999}],
            regions=regions,
        )
    with pytest.raises(NormalizationError, match="duplicate"):
        normalize_dataset(stunting, [base, {**base, "id": 2}], regions=regions)

    anc = dataset("anc_visit_pct")
    with pytest.raises(NormalizationError, match="missing category"):
        normalize_dataset(
            anc,
            [
                {
                    "id": 1,
                    "kode_kabupaten_kota": 3201,
                    "tahun": 2024,
                    "jenis_kunjungan": "",
                    "persentase_kunjungan": "90",
                }
            ],
            regions=regions,
        )
