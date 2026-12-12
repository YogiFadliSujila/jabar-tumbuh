#!/usr/bin/env python
"""Audit denominator datasets and document bad/volatile values.

Applies the rules in ADR-010 and writes ``notebooks/denominator_audit.md`` +
``.json``. Flags are symmetric at ingestion time; this audit focuses on the
denominators themselves and lists the derived indicators they invalidate.
"""

from __future__ import annotations

import argparse
import json
import logging
import statistics
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_settings  # noqa: E402
from app.ingestion.quality import (  # noqa: E402
    BAD_DENOMINATOR,
    DENOMINATOR_VOLATILITY,
    classify_denominator,
    classify_denominator_change,
)

logger = logging.getLogger("audit_denominators")

PROPAGATION = {
    "balita_ditimbang_count": [
        "stunting hitung-ulang (%)",
        "gizi buruk per 1.000 balita ditimbang",
        "underweight BB/U (%)",
        "diare per 1.000 balita ditimbang",
        "rasio puskesmas/posyandu/nakes per 10.000 balita",
    ],
    "ibu_hamil_count": [
        "cakupan tablet Fe (%)",
        "komplikasi per 100 ibu hamil",
        "rasio bidan per 1.000 ibu hamil",
    ],
    "bayi_lahir_count": [
        "BBLR absolut (pct x bayi lahir)",
        "IMD absolut (bila dibuat)",
        "rasio layanan bayi per kelahiran",
    ],
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "config" / "datasets.yaml")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument(
        "--output-md",
        type=Path,
        default=ROOT / "notebooks" / "denominator_audit.md",
    )
    parser.add_argument(
        "--output-json",
        type=Path,
        default=ROOT / "notebooks" / "denominator_audit.json",
    )
    return parser.parse_args(argv)


def to_number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        if "," in text and "." not in text:
            text = text.replace(",", ".")
        try:
            return float(text)
        except ValueError:
            return None
    return None


def audit_dataset(dataset: dict[str, Any], raw_dir: Path) -> dict[str, Any]:
    settings = get_settings()
    record = json.loads((raw_dir / f"{dataset['key']}.json").read_text(encoding="utf-8"))
    value_field = dataset["value_field"]
    rows = record["data"]
    by_region: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_region.setdefault(str(row["kode_kabupaten_kota"]), []).append(row)

    findings: list[dict[str, Any]] = []
    for region_code, region_rows in by_region.items():
        ordered = sorted(region_rows, key=lambda row: int(row["tahun"]))
        values = [to_number(row.get(value_field)) for row in ordered]
        positive = [value for value in values if value is not None and value > 0]
        median = statistics.median(positive) if positive else None
        min_absolute = (
            settings.bad_denominator_min_balita_ditimbang
            if dataset["key"] == "balita_ditimbang_count"
            else None
        )
        for index, row in enumerate(ordered):
            value = values[index]
            previous = values[index - 1] if index > 0 else None
            previous_year = int(ordered[index - 1]["tahun"]) if index > 0 else None
            flags = []
            if (
                classify_denominator(
                    value,
                    median,
                    min_ratio=settings.bad_denominator_min_ratio,
                    min_absolute=min_absolute,
                )
                == BAD_DENOMINATOR
            ):
                flags.append(BAD_DENOMINATOR)
            if (
                previous_year is not None
                and int(row["tahun"]) - previous_year == 1
                and classify_denominator_change(
                    previous,
                    value,
                    min_ratio=settings.denominator_volatility_min_ratio,
                    max_ratio=settings.denominator_volatility_max_ratio,
                )
                == DENOMINATOR_VOLATILITY
            ):
                flags.append(DENOMINATOR_VOLATILITY)
            if not flags:
                continue
            findings.append(
                {
                    "dataset_key": dataset["key"],
                    "kode_kabupaten_kota": region_code,
                    "nama_kabupaten_kota": row["nama_kabupaten_kota"],
                    "tahun": int(row["tahun"]),
                    "nilai": value,
                    "median_wilayah": median,
                    "rasio_median": round(value / median, 4) if value and median else None,
                    "tahun_sebelumnya": previous_year,
                    "nilai_sebelumnya": previous,
                    "flags": flags,
                }
            )

    bad = sum(BAD_DENOMINATOR in item["flags"] for item in findings)
    volatile = sum(DENOMINATOR_VOLATILITY in item["flags"] for item in findings)
    return {
        "dataset_key": dataset["key"],
        "title": dataset.get("title"),
        "value_field": value_field,
        "rows": len(rows),
        "regions": len(by_region),
        "bad_denominator": bad,
        "denominator_volatility": volatile,
        "findings": findings,
        "propagation": PROPAGATION.get(dataset["key"], []),
    }


def render_markdown(result: dict[str, Any]) -> str:
    lines = [
        "# Audit Penyebut (Denominator)",
        "",
        f"Dibuat: {result['generated_at']}.",
        "Aturan (ADR-010): `bad_denominator` = hilang/non-positif, <1% median wilayah, "
        "atau <1.000 untuk balita ditimbang; `denominator_volatility` = perubahan "
        "tahun-ke-tahun <0,25x atau >4x. Flag hanya menandai untuk review; nilai tidak dihapus.",
        "",
        "## Ringkasan",
        "",
        "| Dataset | Baris | Wilayah | bad_denominator | denominator_volatility |",
        "|---|---:|---:|---:|---:|",
    ]
    for item in result["datasets"]:
        lines.append(
            f"| {item['dataset_key']} | {item['rows']} | {item['regions']} | "
            f"{item['bad_denominator']} | {item['denominator_volatility']} |"
        )
    lines.extend(
        [
            "",
            "## Temuan",
            "",
            "| Dataset | Wilayah | Tahun | Nilai | Median wilayah | Rasio | Flag "
            "| Nilai sebelumnya |",
            "|---|---|---:|---:|---:|---:|---|---:|",
        ]
    )
    for item in result["datasets"]:
        for finding in item["findings"]:
            lines.append(
                f"| {item['dataset_key']} | {finding['nama_kabupaten_kota']} | "
                f"{finding['tahun']} | {finding['nilai']} | "
                f"{finding['median_wilayah']} | {finding['rasio_median']} | "
                f"{', '.join(finding['flags'])} | {finding['nilai_sebelumnya']} |"
            )
    lines.extend(["", "## Propagasi ke indikator turunan", ""])
    for item in result["datasets"]:
        lines.append(f"### {item['dataset_key']}")
        lines.append("")
        for derived in item["propagation"]:
            lines.append(f"- {derived}")
        lines.append(
            "- Baris penyebut ber-flag membuat rasio turunan ikut ber-flag; "
            "indikator turunan tidak boleh masuk analitik default."
        )
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    manifest = yaml.safe_load(args.manifest.read_text(encoding="utf-8"))
    denominators = [
        dataset for dataset in manifest["datasets"] if dataset.get("role") == "denominator"
    ]
    if len(denominators) != 3:
        logger.error("Expected 3 denominator datasets, got %d", len(denominators))
        return 1

    result = {
        "generated_at": datetime.now(UTC).isoformat(),
        "datasets": [audit_dataset(dataset, args.raw_dir) for dataset in denominators],
    }
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.write_text(render_markdown(result), encoding="utf-8")
    args.output_json.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    logger.info("Wrote %s and %s", args.output_md, args.output_json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
