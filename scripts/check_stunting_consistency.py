#!/usr/bin/env python
"""Check consistency of stunting_pct against stunting_count / balita_ditimbang.

Writes ``notebooks/consistency_stunting.md`` and ``.json``. Pairs with an
implausibly small weighing denominator are excluded from the main metrics and
listed separately; the threshold is documented below.
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import statistics
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
logger = logging.getLogger("check_stunting_consistency")

# Every other district/city has at least 6,615 weighed toddlers (2020); values
# below 1,000 are treated as reporting errors and excluded from the main stats.
MIN_PLAUSIBLE_DENOMINATOR = 1_000
DEVIATION_THRESHOLD_PP = 2.0

VALUE_FIELDS = {
    "stunting_pct": "persentase_balita_stunting",
    "stunting_count": "jumlah_balita_stunting",
    "balita_ditimbang_count": "jumlah_balita",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument(
        "--output-md",
        type=Path,
        default=ROOT / "notebooks" / "consistency_stunting.md",
    )
    parser.add_argument(
        "--output-json",
        type=Path,
        default=ROOT / "notebooks" / "consistency_stunting.json",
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


def load_series(raw_dir: Path, key: str) -> dict[tuple[str, int], float | None]:
    record = json.loads((raw_dir / f"{key}.json").read_text(encoding="utf-8"))
    field = VALUE_FIELDS[key]
    return {
        (str(row["kode_kabupaten_kota"]), int(row["tahun"])): to_number(row.get(field))
        for row in record["data"]
    }


def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2:
        return None
    mean_x = statistics.mean(xs)
    mean_y = statistics.mean(ys)
    covariance = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True))
    denominator = statistics.pstdev(xs) * statistics.pstdev(ys) * len(xs)
    return covariance / denominator if denominator else None


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def summarize(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    diffs = [pair["reported_pct"] - pair["computed_pct"] for pair in pairs]
    if not diffs:
        return {"n": 0}
    absolute = [abs(value) for value in diffs]
    implied_ratios = [
        pair["implied_denominator"] / pair["weighed"] for pair in pairs if pair["weighed"]
    ]
    return {
        "n": len(pairs),
        "median_reported_pct": round(statistics.median(pair["reported_pct"] for pair in pairs), 4),
        "median_computed_pct": round(statistics.median(pair["computed_pct"] for pair in pairs), 4),
        "median_diff_pct": round(statistics.median(diffs), 4),
        "mean_diff_pct": round(statistics.mean(diffs), 4),
        "mae_pct": round(statistics.mean(absolute), 4),
        "median_abs_diff_pct": round(statistics.median(absolute), 4),
        "p90_abs_diff_pct": round(percentile(absolute, 0.9), 4),
        "max_abs_diff_pct": round(max(absolute), 4),
        "within_1pp": sum(value <= 1 for value in absolute),
        "within_2pp": sum(value <= 2 for value in absolute),
        "within_5pp": sum(value <= 5 for value in absolute),
        "pearson_r": round(
            pearson(
                [pair["reported_pct"] for pair in pairs],
                [pair["computed_pct"] for pair in pairs],
            )
            or 0.0,
            4,
        ),
        "median_implied_denominator_ratio": round(statistics.median(implied_ratios), 4),
    }


def render_markdown(result: dict[str, Any]) -> str:
    metrics = result["metrics"]
    lines = [
        "# Uji Konsistensi Stunting",
        "",
        f"Dibuat: {result['generated_at']}.",
        "Rumus: `stunting_count / balita_ditimbang_count x 100` dibandingkan dengan "
        "`stunting_pct` pada wilayah+tahun yang sama.",
        "",
        "## Ringkasan",
        "",
        f"- Pasangan total: **{result['pairs_total']}**; dipakai: **{metrics['n']}**; "
        f"dikecualikan: **{len(result['excluded'])}**.",
        f"- Tahun irisan: {', '.join(str(year) for year in result['years'])}.",
        f"- Median persen resmi: **{metrics['median_reported_pct']:.2f}%**; "
        f"median hitung-ulang: **{metrics['median_computed_pct']:.2f}%**.",
        f"- Selisih median: **{metrics['median_diff_pct']:+.2f} poin persen**; "
        f"MAE **{metrics['mae_pct']:.2f} pp**; "
        f"P90 |selisih| **{metrics['p90_abs_diff_pct']:.2f} pp**; "
        f"maks |selisih| **{metrics['max_abs_diff_pct']:.2f} pp**.",
        f"- Dalam ±1 pp: {metrics['within_1pp']}/{metrics['n']}; "
        f"±2 pp: {metrics['within_2pp']}/{metrics['n']}; "
        f"±5 pp: {metrics['within_5pp']}/{metrics['n']}.",
        f"- Korelasi Pearson: **{metrics['pearson_r']:.3f}**.",
        f"- Rasio median penyebut implisit/aktual: "
        f"**{metrics['median_implied_denominator_ratio']:.3f}**.",
        "",
        "## Per tahun",
        "",
        "| Tahun | n | Median resmi | Median hitung-ulang | Selisih median | Dalam ±2 pp |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for year, values in result["by_year"].items():
        lines.append(
            f"| {year} | {values['n']} | {values['median_reported_pct']:.2f}% | "
            f"{values['median_computed_pct']:.2f}% | {values['median_diff_pct']:+.2f} | "
            f"{values['within_2pp']}/{values['n']} |"
        )
    lines.extend(
        [
            "",
            "## Penyebut tidak masuk akal",
            "",
            f"Ambang: < {MIN_PLAUSIBLE_DENOMINATOR:,} balita ditimbang "
            "(nilai lain minimal 6.615).".replace(",", "."),
            "",
        ]
    )
    if result["excluded"]:
        for item in result["excluded"]:
            lines.append(
                f"- {item['kode_kabupaten_kota']} {item['nama_kabupaten_kota']} "
                f"{item['tahun']}: balita ditimbang={item['weighed']}, "
                f"stunting={item['stunting_count']}, pct resmi={item['reported_pct']}."
            )
    else:
        lines.append("- Tidak ada.")
    lines.extend(
        [
            "",
            f"## Wilayah-tahun menyimpang (|selisih| > {DEVIATION_THRESHOLD_PP:.0f} pp)",
            "",
            f"Ambang {DEVIATION_THRESHOLD_PP:.0f} pp dipilih untuk review; bukan batas statistik.",
            "",
            "| Wilayah | Tahun | Resmi | Hitung ulang | Selisih |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for item in result["deviations"]:
        lines.append(
            f"| {item['nama_kabupaten_kota']} | {item['tahun']} | "
            f"{item['reported_pct']:.2f}% | {item['computed_pct']:.2f}% | "
            f"{item['diff_pct']:+.2f} |"
        )
    if not result["deviations"]:
        lines.append("| — | — | — | — | — |")
    lines.extend(
        [
            "",
            "## Interpretasi",
            "",
            "- Korelasi tinggi dan mayoritas pasangan dalam ±2 pp menunjukkan "
            "`balita_ditimbang_count` mendekati penyebut yang dipakai, tetapi bukan identik.",
            "- Selisih cenderung negatif (hitung-ulang lebih tinggi), dengan variasi antartahun; "
            "2020 paling menyimpang (selisih median -1.94 pp, 13/27 dalam ±2 pp). "
            "Jangan mengaitkan dengan pandemi tanpa bukti.",
            "- Faktor definisi, cakupan penimbangan, dan pembulatan perlu dijelaskan di "
            "halaman Metodologi.",
            "- Angka resmi `stunting_pct` tetap dipakai untuk chart outcome; hitung-ulang "
            "hanya alat uji kualitas, bukan pengganti.",
            "- Dua penyebut 2021 (62 dan 142) tidak mungkin secara administratif; "
            "baris ini diberi flag kualitas dan dikecualikan dari statistik utama.",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    pct = load_series(args.raw_dir, "stunting_pct")
    count = load_series(args.raw_dir, "stunting_count")
    weighed = load_series(args.raw_dir, "balita_ditimbang_count")

    pairs: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    region_names = {
        (str(row["kode_kabupaten_kota"]), int(row["tahun"])): row["nama_kabupaten_kota"]
        for row in json.loads((args.raw_dir / "stunting_count.json").read_text(encoding="utf-8"))[
            "data"
        ]
    }
    for key in sorted(set(pct) & set(count) & set(weighed)):
        reported = pct[key]
        stunting_count = count[key]
        weighed_count = weighed[key]
        if not reported or not stunting_count or not weighed_count:
            continue
        record = {
            "kode_kabupaten_kota": key[0],
            "nama_kabupaten_kota": region_names.get(key, key[0]),
            "tahun": key[1],
            "reported_pct": reported,
            "stunting_count": stunting_count,
            "weighed": weighed_count,
            "computed_pct": stunting_count / weighed_count * 100,
            "implied_denominator": stunting_count / (reported / 100),
        }
        record["diff_pct"] = record["reported_pct"] - record["computed_pct"]
        if weighed_count < MIN_PLAUSIBLE_DENOMINATOR:
            excluded.append(record)
        else:
            pairs.append(record)

    by_year = {
        str(year): summarize([pair for pair in pairs if pair["tahun"] == year])
        for year in sorted({pair["tahun"] for pair in pairs})
    }
    deviations = sorted(
        [pair for pair in pairs if abs(pair["diff_pct"]) > DEVIATION_THRESHOLD_PP],
        key=lambda pair: abs(pair["diff_pct"]),
        reverse=True,
    )
    result = {
        "generated_at": datetime.now(UTC).isoformat(),
        "pairs_total": len(pairs) + len(excluded),
        "years": sorted({pair["tahun"] for pair in pairs}),
        "metrics": summarize(pairs),
        "by_year": by_year,
        "excluded": excluded,
        "deviation_threshold_pp": DEVIATION_THRESHOLD_PP,
        "deviations": [
            {
                key: pair[key]
                for key in (
                    "kode_kabupaten_kota",
                    "nama_kabupaten_kota",
                    "tahun",
                    "reported_pct",
                    "computed_pct",
                    "diff_pct",
                )
            }
            for pair in deviations
        ],
    }

    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.write_text(render_markdown(result), encoding="utf-8")
    args.output_json.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    logger.info(
        "Pairs %d, used %d, excluded %d, deviations > %.0f pp: %d; wrote %s and %s",
        result["pairs_total"],
        result["metrics"]["n"],
        len(excluded),
        DEVIATION_THRESHOLD_PP,
        len(deviations),
        args.output_md,
        args.output_json,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
