#!/usr/bin/env python
"""Build an indicator x year availability matrix from raw snapshots.

Writes ``notebooks/availability_matrix.md`` + ``.json``. A cell is the number
of rows for that dataset/year; ``*`` means fewer than 27 x categories rows.
"""

from __future__ import annotations

import argparse
import json
import logging
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
logger = logging.getLogger("availability_matrix")
YEARS = list(range(2005, 2026))
REGIONS = 27


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "config" / "datasets.yaml")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument(
        "--output-md",
        type=Path,
        default=ROOT / "notebooks" / "availability_matrix.md",
    )
    parser.add_argument(
        "--output-json",
        type=Path,
        default=ROOT / "notebooks" / "availability_matrix.json",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    manifest = yaml.safe_load(args.manifest.read_text(encoding="utf-8"))
    datasets = []
    chart_windows: dict[str, list[int]] = {"C15_full_chain": [], "C16_both_types": []}

    for dataset in manifest["datasets"]:
        record = json.loads((args.raw_dir / f"{dataset['key']}.json").read_text(encoding="utf-8"))
        rows = record["data"]
        category_field = dataset.get("category_field")
        categories = (
            sorted({str(row.get(category_field)) for row in rows}) if category_field else []
        )
        expected = REGIONS * max(1, len(categories))
        year_counts = Counter(int(row["tahun"]) for row in rows)
        group_counts = Counter((int(row["tahun"]), str(row.get(category_field))) for row in rows)
        cells = {}
        full_years = []
        present_years = []
        for year in YEARS:
            count = year_counts.get(year, 0)
            if count:
                present_years.append(year)
            if count >= expected:
                full_years.append(year)
                cells[str(year)] = str(count)
            elif count:
                cells[str(year)] = f"{count}*"
            else:
                cells[str(year)] = "—"

        if dataset["key"] == "anc_visit_pct":
            for year in YEARS:
                if all(group_counts.get((year, cat), 0) >= REGIONS for cat in ("K1", "K4", "K6")):
                    chart_windows["C15_full_chain"].append(year)
        if dataset["key"] == "tablet_fe_by_type":
            for year in YEARS:
                if all(group_counts.get((year, cat), 0) >= REGIONS for cat in ("FE1", "FE3")):
                    chart_windows["C16_both_types"].append(year)

        datasets.append(
            {
                "dataset_key": dataset["key"],
                "category_field": category_field,
                "categories": categories,
                "expected_rows_per_year": expected,
                "year_counts": dict(sorted(year_counts.items())),
                "cells": cells,
                "present_years": present_years,
                "full_grid_years": full_years,
                "missing_years": [
                    year
                    for year in range(min(present_years), max(present_years) + 1)
                    if year not in present_years
                ]
                if present_years
                else [],
            }
        )

    generated_at = datetime.now(UTC).isoformat()
    c15_years = ", ".join(map(str, chart_windows["C15_full_chain"])) or "tidak ada"
    c16_years = ", ".join(map(str, chart_windows["C16_both_types"])) or "tidak ada"
    lines = [
        "# Matriks Ketersediaan Indikator x Tahun",
        "",
        f"Dibuat: {generated_at}.",
        "Sel = jumlah baris; `*` = kurang dari 27 x jumlah kategori. "
        "`—` = tidak ada baris pada tahun itu.",
        "",
        "## Jendela chart",
        "",
        f"- C15 (K1+K4+K6 lengkap per wilayah): **{c15_years}**.",
        f"- C16 (FE1+FE3 lengkap per wilayah): **{c16_years}**.",
        "",
        "## Matriks",
        "",
        "| Dataset | Kategori | " + " | ".join(f"'{str(year)[2:]}" for year in YEARS) + " |",
        "|---|---|" + "---:|" * len(YEARS),
    ]
    for item in datasets:
        lines.append(
            f"| {item['dataset_key']} | {len(item['categories']) or '—'} | "
            + " | ".join(item["cells"][str(year)] for year in YEARS)
            + " |"
        )
    lines.extend(
        [
            "",
            "## Catatan",
            "",
            "- Matriks memakai kategori global per dataset; tahun dengan kategori belum lengkap "
            "ditandai `*` meski semua wilayah ada.",
            "- C15 hanya boleh memakai jendela K1/K4/K6 lengkap; C16 membandingkan FE1/FE3 "
            "hanya pada tahun keduanya tersedia penuh.",
            "- Tahun di luar rentang dataset ditandai `—`; jangan mengisi dengan nol.",
        ]
    )

    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.write_text("\n".join(lines), encoding="utf-8")
    args.output_json.write_text(
        json.dumps(
            {
                "generated_at": generated_at,
                "years": YEARS,
                "datasets": datasets,
                "chart_windows": chart_windows,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    logger.info("Wrote %s and %s", args.output_md, args.output_json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
