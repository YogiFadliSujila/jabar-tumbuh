#!/usr/bin/env python
"""Robustness checks for Phase 3 insights.

Writes ``notebooks/eda_robustness.md`` + ``.json``. Focus: trend/inequality,
2020 shock, regional divergence, burden-vs-rate, panel correlations with
region and year controls, service cascade, Fe gap, capacity.
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.db.database import get_engine  # noqa: E402

logger = logging.getLogger("eda_robustness")
EXCLUDE = {
    "suspect_zero",
    "negative",
    "bad_denominator",
    "denominator_volatility",
    "over_100_invalid",
    "ceiling_100",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-md", type=Path, default=ROOT / "notebooks" / "eda_robustness.md")
    parser.add_argument(
        "--output-json", type=Path, default=ROOT / "notebooks" / "eda_robustness.json"
    )
    return parser.parse_args(argv)


def read(query: str) -> pd.DataFrame:
    return pd.read_sql(query, get_engine())


def flags_of(value: Any) -> set[str]:
    if isinstance(value, list):
        return set(value)
    if isinstance(value, str):
        return set(value.strip("{}").split(",")) if value else set()
    try:
        return set(value)
    except TypeError:
        return set()


def clean(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return frame.copy()
    return frame[~frame["flags"].apply(lambda value: bool(flags_of(value) & EXCLUDE))].copy()


def gini(values: list[float]) -> float:
    ordered = sorted(value for value in values if value >= 0)
    if not ordered or sum(ordered) == 0:
        return math.nan
    n = len(ordered)
    cumulative = sum((index + 1) * value for index, value in enumerate(ordered))
    return (2 * cumulative) / (n * sum(ordered)) - (n + 1) / n


def inequality(values: list[float]) -> dict[str, float]:
    p10, p90 = np.percentile(values, [10, 90])
    return {
        "median": round(float(np.median(values)), 4),
        "cv": round(float(np.std(values, ddof=1) / np.mean(values)), 4),
        "gini": round(gini(values), 4),
        "p90_p10": round(float(p90 / p10), 4) if p10 else math.nan,
    }


def pct_frame() -> pd.DataFrame:
    frame = read(
        "select region_code, year, value::float8 value, flags from core.observation "
        "where dataset_key='stunting_pct' and category=''"
    )
    return clean(frame)


def trend_metrics(pct: pd.DataFrame) -> dict[str, Any]:
    wide = pct.pivot_table(index="region_code", columns="year", values="value")
    by_year = {
        int(year): inequality(group["value"].tolist()) for year, group in pct.groupby("year")
    }
    count = read(
        "select region_code, year, value::float8 value from core.observation "
        "where dataset_key='stunting_count' and category=''"
    )
    weighed = read(
        "select region_code, year, value::float8 value, flags from core.observation "
        "where dataset_key='balita_ditimbang_count' and category=''"
    )
    weighed = clean(weighed)
    count_wide = count.pivot_table(index="region_code", columns="year", values="value")
    weighed_wide = weighed.pivot_table(index="region_code", columns="year", values="value")
    d_pct = (wide[2020] - wide[2019]).dropna()
    d_count = (count_wide[2020] - count_wide[2019]).dropna()
    d_weighed = (weighed_wide[2020] - weighed_wide[2019]).dropna()
    joined = pd.DataFrame({"d_pct": d_pct, "d_count": d_count, "d_weighed": d_weighed}).dropna()
    changes = (wide[2024] - wide[2019]).dropna().sort_values()
    return {
        "median_2019": by_year[2019]["median"],
        "median_2024": by_year[2024]["median"],
        "change_2019_2024_pp": round(by_year[2024]["median"] - by_year[2019]["median"], 4),
        "median_2014": by_year[2014]["median"],
        "change_2014_2024_pp": round(by_year[2024]["median"] - by_year[2014]["median"], 4),
        "inequality_2019": by_year[2019],
        "inequality_2024": by_year[2024],
        "improved_2019_2024": int((changes < 0).sum()),
        "worsened_2019_2024": int((changes > 0).sum()),
        "best_change": {int(k): round(float(v), 4) for k, v in changes.head(5).items()},
        "worst_change": {int(k): round(float(v), 4) for k, v in changes.tail(5).items()},
        "shock_2020": {
            "n": len(joined),
            "median_d_pct_pp": round(float(joined["d_pct"].median()), 4),
            "worsened": int((joined["d_pct"] > 0).sum()),
            "median_d_count": round(float(joined["d_count"].median()), 1),
            "count_up": int((joined["d_count"] > 0).sum()),
            "median_d_weighed": round(float(joined["d_weighed"].median()), 1),
            "weighed_down": int((joined["d_weighed"] < 0).sum()),
            "rho_count_pct": round(
                float(stats.spearmanr(joined["d_count"], joined["d_pct"]).statistic), 4
            ),
            "rho_weighed_pct": round(
                float(stats.spearmanr(joined["d_weighed"], joined["d_pct"]).statistic), 4
            ),
        },
    }


def burden_metrics() -> dict[str, Any]:
    pct = read(
        "select region_code, r.nama region_name, value::float8 pct "
        "from core.observation o join core.region r on r.kode_kabupaten_kota=o.region_code "
        "where dataset_key='stunting_pct' and year=2024 and category=''"
    )
    count = read(
        "select region_code, value::float8 count from core.observation "
        "where dataset_key='stunting_count' and year=2024 and category=''"
    )
    frame = pct.merge(count, on="region_code")
    top_rate = frame.sort_values("pct", ascending=False).head(10)
    top_burden = frame.sort_values("count", ascending=False).head(10)
    return {
        "top_rate": top_rate.to_dict("records"),
        "top_burden": top_burden.to_dict("records"),
        "overlap_top5": sorted(
            set(frame.sort_values("pct", ascending=False).head(5)["region_name"])
            & set(frame.sort_values("count", ascending=False).head(5)["region_name"])
        ),
        "bogor": frame[frame["region_name"] == "KABUPATEN BOGOR"].to_dict("records"),
        "bandung": frame[frame["region_name"] == "KABUPATEN BANDUNG"].to_dict("records"),
    }


def predictor_frames() -> dict[str, pd.DataFrame]:
    frames = {
        "sanitasi_layak_pct": read(
            "select region_code, year, value::float8 value, flags from core.observation "
            "where dataset_key='sanitasi_layak_pct' and category=''"
        ),
        "asi_eksklusif_pct": read(
            "select region_code, year, value::float8 value, flags from core.observation "
            "where dataset_key='asi_eksklusif_pct' and category=''"
        ),
        "imd_pct": read(
            "select region_code, year, value::float8 value, flags from core.observation "
            "where dataset_key='imd_pct' and category=''"
        ),
        "bblr_pct": read(
            "select region_code, year, value::float8 value, flags from core.observation "
            "where dataset_key='bblr_pct' and category=''"
        ),
        "underweight_pct": read(
            "select region_code, year, pct::float8 value, flags from mart.v_underweight_pct"
        ),
        "anc_k4_pct": read(
            "select region_code, year, value::float8 value, flags from core.observation "
            "where dataset_key='anc_visit_pct' and category='K4'"
        ),
        "persalinan_fasyankes_pct": read(
            "select region_code, year, value::float8 value, flags from core.observation "
            "where dataset_key='persalinan_fasyankes_pct' and category=''"
        ),
        "puskesmas_per_10000": read(
            "select region_code, year, ratio::float8 value, flags from mart.v_capacity_ratios "
            "where indicator='puskesmas_per_10000_balita'"
        ),
        "diare_per_1000": read(
            "select region_code, year, per_1000::float8 value, flags from mart.v_diare_per_1000"
        ),
    }
    return frames


def panel_metrics(pct: pd.DataFrame) -> list[dict[str, Any]]:
    results = []
    for name, predictor in predictor_frames().items():
        predictor = clean(predictor)
        merged = pct.merge(predictor, on=["region_code", "year"], suffixes=("_y", "_x")).dropna()
        if len(merged) < 20:
            continue
        pooled = stats.spearmanr(merged["value_y"], merged["value_x"])
        merged["y_region"] = merged["value_y"] - merged.groupby("region_code")["value_y"].transform(
            "mean"
        )
        merged["x_region"] = merged["value_x"] - merged.groupby("region_code")["value_x"].transform(
            "mean"
        )
        within = stats.spearmanr(merged["y_region"], merged["x_region"])
        grand_y, grand_x = merged["value_y"].mean(), merged["value_x"].mean()
        merged["y_two"] = (
            merged["value_y"]
            - merged.groupby("region_code")["value_y"].transform("mean")
            - merged.groupby("year")["value_y"].transform("mean")
            + grand_y
        )
        merged["x_two"] = (
            merged["value_x"]
            - merged.groupby("region_code")["value_x"].transform("mean")
            - merged.groupby("year")["value_x"].transform("mean")
            + grand_x
        )
        two = stats.spearmanr(merged["y_two"], merged["x_two"])
        results.append(
            {
                "indicator": name,
                "n": len(merged),
                "pooled_rho": round(float(pooled.statistic), 4),
                "pooled_p": round(float(pooled.pvalue), 6),
                "within_rho": round(float(within.statistic), 4),
                "within_p": round(float(within.pvalue), 6),
                "twoway_rho": round(float(two.statistic), 4),
                "twoway_p": round(float(two.pvalue), 6),
            }
        )
    return results


def service_metrics() -> dict[str, Any]:
    anc = read(
        "select region_code, year, category, value::float8 value, flags "
        "from core.observation where dataset_key='anc_visit_pct' and year=2024"
    )
    pivot = anc.pivot_table(index="region_code", columns="category", values="value")
    gaps = []
    for code, row in pivot.iterrows():
        if {"K1", "K4", "K6"}.issubset(row.index) and row[["K1", "K4", "K6"]].notna().all():
            gaps.append(
                {
                    "region_code": int(code),
                    "K1": float(row["K1"]),
                    "K4": float(row["K4"]),
                    "K6": float(row["K6"]),
                    "gap_k1_k4": float(row["K1"] - row["K4"]),
                    "gap_k4_k6": float(row["K4"] - row["K6"]),
                }
            )
    frame = pd.DataFrame(gaps)
    fe = read(
        "select region_code, year, tablet_type, coverage_pct::float8 coverage, flags "
        "from mart.v_fe_coverage where year=2018"
    )
    fe_pivot = fe.pivot_table(index="region_code", columns="tablet_type", values="coverage")
    fe_gap = (
        (fe_pivot["FE1"] - fe_pivot["FE3"]).dropna()
        if {"FE1", "FE3"}.issubset(fe_pivot)
        else pd.Series(dtype=float)
    )
    return {
        "cascade_2024": {
            "n": len(frame),
            "median_k1": round(float(frame["K1"].median()), 4),
            "median_k4": round(float(frame["K4"].median()), 4),
            "median_k6": round(float(frame["K6"].median()), 4),
            "median_gap_k1_k4": round(float(frame["gap_k1_k4"].median()), 4),
            "median_gap_k4_k6": round(float(frame["gap_k4_k6"].median()), 4),
            "large_gaps": frame.sort_values("gap_k1_k4", ascending=False)
            .head(5)[["region_code", "gap_k1_k4"]]
            .to_dict("records"),
        },
        "fe_2018": {
            "n": len(fe_gap),
            "median_fe1": round(float(fe_pivot["FE1"].median()), 4),
            "median_fe3": round(float(fe_pivot["FE3"].median()), 4),
            "median_gap": round(float(fe_gap.median()), 4) if len(fe_gap) else None,
            "negative_gap_regions": int((fe_gap < 0).sum()),
        },
    }


def capacity_metrics() -> dict[str, Any]:
    ratios = read(
        "select region_code, year, indicator, ratio::float8 ratio, flags "
        "from mart.v_capacity_ratios where year=2024"
    )
    ratios = clean(ratios)
    return {
        indicator: {
            "median": round(float(group["ratio"].median()), 4),
            "low": group.sort_values("ratio").head(5)[["region_code", "ratio"]].to_dict("records"),
            "high": group.sort_values("ratio", ascending=False)
            .head(5)[["region_code", "ratio"]]
            .to_dict("records"),
        }
        for indicator, group in ratios.groupby("indicator")
    }


def render(result: dict[str, Any]) -> str:
    trend = result["trend"]
    lines = [
        "# Uji Ketahanan Insight Fase 3",
        "",
        f"Dibuat: {result['generated_at']}.",
        "Korelasi panel memakai tiga pendekatan: pooled, within-region (demean wilayah), "
        "dan two-way (wilayah+tahun). Nilai ber-flag kualitas inti dikeluarkan.",
        "",
        "## Tren & ketimpangan",
        "",
        f"- Median 2019 {trend['median_2019']}% → 2024 {trend['median_2024']}% "
        f"({trend['change_2019_2024_pp']:+.2f} pp).",
        f"- Median 2014 {trend['median_2014']}% → 2024 {trend['median_2024']}% "
        f"({trend['change_2014_2024_pp']:+.2f} pp).",
        f"- 2019: CV {trend['inequality_2019']['cv']}, Gini {trend['inequality_2019']['gini']}, "
        f"P90/P10 {trend['inequality_2019']['p90_p10']}.",
        f"- 2024: CV {trend['inequality_2024']['cv']}, Gini {trend['inequality_2024']['gini']}, "
        f"P90/P10 {trend['inequality_2024']['p90_p10']}.",
        f"- 2019→2024: membaik {trend['improved_2019_2024']}, memburuk "
        f"{trend['worsened_2019_2024']} dari 27.",
        "",
        "## Guncangan 2020",
        "",
        f"- Median Δ stunting {trend['shock_2020']['median_d_pct_pp']:+.2f} pp; "
        f"memburuk {trend['shock_2020']['worsened']}/27.",
        f"- Median Δ stunting_count {trend['shock_2020']['median_d_count']:+.0f}; "
        f"naik di {trend['shock_2020']['count_up']}/27.",
        f"- Median Δ balita ditimbang {trend['shock_2020']['median_d_weighed']:+.0f}; "
        f"turun di {trend['shock_2020']['weighed_down']}/27.",
        f"- rho Δcount vs Δpct {trend['shock_2020']['rho_count_pct']}; "
        f"rho Δweighed vs Δpct {trend['shock_2020']['rho_weighed_pct']}.",
        "",
        "## Korelasi panel stunting-determinan",
        "",
        "| Indikator | n | Pooled rho (p) | Within-region rho (p) | Two-way rho (p) |",
        "|---|---:|---|---|---|",
    ]
    for row in result["panel"]:
        lines.append(
            f"| {row['indicator']} | {row['n']} | {row['pooled_rho']} "
            f"({row['pooled_p']}) | {row['within_rho']} ({row['within_p']}) | "
            f"{row['twoway_rho']} ({row['twoway_p']}) |"
        )
    cascade = result["services"]["cascade_2024"]
    fe = result["services"]["fe_2018"]
    lines.extend(
        [
            "",
            "## Layanan",
            "",
            f"- Cascade 2024 (n={cascade['n']}): median K1 {cascade['median_k1']}%, "
            f"K4 {cascade['median_k4']}%, K6 {cascade['median_k6']}%; gap K1-K4 "
            f"{cascade['median_gap_k1_k4']} pp, K4-K6 {cascade['median_gap_k4_k6']} pp.",
            f"- Fe 2018 (n={fe['n']}): median FE1 {fe['median_fe1']}%, FE3 "
            f"{fe['median_fe3']}%, gap {fe['median_gap']} pp; {fe['negative_gap_regions']} "
            "wilayah FE3 > FE1.",
            "",
            "## Beban vs tingkat (2024)",
            "",
            f"- Top-5 tingkat dan top-5 beban: "
            f"{', '.join(result['burden']['overlap_top5']) or 'tidak ada'}.",
            f"- Bogor: {result['burden']['bogor'][0]['pct']}% / "
            f"{result['burden']['bogor'][0]['count']:.0f} kasus.",
            f"- Bandung: {result['burden']['bandung'][0]['pct']}% / "
            f"{result['burden']['bandung'][0]['count']:.0f} kasus.",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    from datetime import UTC, datetime

    pct = pct_frame()
    result = {
        "generated_at": datetime.now(UTC).isoformat(),
        "trend": trend_metrics(pct),
        "panel": panel_metrics(pct),
        "services": service_metrics(),
        "capacity": capacity_metrics(),
        "burden": burden_metrics(),
    }
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.write_text(render(result), encoding="utf-8")
    args.output_json.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, default=float),
        encoding="utf-8",
    )
    logger.info("Wrote %s and %s", args.output_md, args.output_json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
