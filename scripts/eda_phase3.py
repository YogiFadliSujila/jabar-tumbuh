#!/usr/bin/env python
"""Phase 3 EDA: stunting trend, inequality, changes, correlations, services.

Reads the verified database (core.observation + mart views) and writes
``notebooks/eda_phase3.md`` + ``.json``. No raw API calls.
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

logger = logging.getLogger("eda_phase3")
SEED = 42
BAD_FLAGS = {
    "suspect_zero",
    "negative",
    "bad_denominator",
    "denominator_volatility",
    "over_100_invalid",
    "ceiling_100",
    "number_format_repaired",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-md", type=Path, default=ROOT / "notebooks" / "eda_phase3.md")
    parser.add_argument("--output-json", type=Path, default=ROOT / "notebooks" / "eda_phase3.json")
    return parser.parse_args(argv)


def read_sql(query: str) -> pd.DataFrame:
    return pd.read_sql(query, get_engine())


def flags_of(value: Any) -> set[str]:
    if value is None:
        return set()
    if isinstance(value, list):
        return set(value)
    if isinstance(value, str):
        return {part for part in value.strip("{}").split(",") if part}
    return set()


def clean_frame(frame: pd.DataFrame, *, drop_target_estimates: bool = True) -> pd.DataFrame:
    if frame.empty:
        return frame.copy()
    exclude = set(BAD_FLAGS)
    if drop_target_estimates:
        exclude.add("over_100_target_estimate")
    flags = frame["flags"].apply(flags_of)
    return frame[~flags.apply(lambda values: bool(values & exclude))].copy()


def gini(values: list[float]) -> float:
    positive = sorted(value for value in values if value >= 0)
    if not positive or sum(positive) == 0:
        return math.nan
    n = len(positive)
    cumulative = sum((index + 1) * value for index, value in enumerate(positive))
    return (2 * cumulative) / (n * sum(positive)) - (n + 1) / n


def p90_p10(values: list[float]) -> float:
    if not values:
        return math.nan
    p10, p90 = np.percentile(values, [10, 90])
    return p90 / p10 if p10 else math.nan


def trend_tables() -> dict[str, Any]:
    pct = read_sql(
        """
        select o.region_code, r.nama as region_name, o.year, o.value::float8 as value,
               o.flags
        from core.observation o
        join core.region r on r.kode_kabupaten_kota = o.region_code
        where o.dataset_key = 'stunting_pct' and o.category = ''
        """
    )
    pct = clean_frame(pct)
    yearly = []
    for year, group in pct.groupby("year"):
        values = group["value"].tolist()
        yearly.append(
            {
                "year": int(year),
                "n": len(values),
                "median": round(float(np.median(values)), 4),
                "q1": round(float(np.percentile(values, 25)), 4),
                "q3": round(float(np.percentile(values, 75)), 4),
                "min": round(min(values), 4),
                "max": round(max(values), 4),
                "cv": round(float(np.std(values, ddof=1) / np.mean(values)), 4),
                "gini": round(gini(values), 4),
                "p90_p10": round(p90_p10(values), 4),
            }
        )

    weighted = read_sql(
        """
        select region_code, region_name, year, reported_pct::float8 as value,
               weighed::float8 as weighed, flags
        from mart.v_stunting_recompute
        """
    )
    weighted = clean_frame(weighted)
    weighted_yearly = []
    for year, group in weighted.groupby("year"):
        group = group.dropna(subset=["weighed"])
        group = group[group["weighed"] > 0]
        if group.empty:
            continue
        weighted_yearly.append(
            {
                "year": int(year),
                "n": len(group),
                "weighted_mean": round(
                    float(np.average(group["value"], weights=group["weighed"])), 4
                ),
            }
        )

    return {"yearly": yearly, "weighted": weighted_yearly, "pct": pct}


def change_tables(pct: pd.DataFrame) -> dict[str, Any]:
    wide = pct.pivot_table(index=["region_code", "region_name"], columns="year", values="value")
    rows = []
    for (code, name), row in wide.iterrows():
        if 2019 in row and 2024 in row and pd.notna(row[2019]) and pd.notna(row[2024]):
            rows.append(
                {
                    "region_code": int(code),
                    "region_name": name,
                    "pct_2019": round(float(row[2019]), 4),
                    "pct_2024": round(float(row[2024]), 4),
                    "change_pp": round(float(row[2024] - row[2019]), 4),
                }
            )
    changes = pd.DataFrame(rows)
    return {
        "n": len(changes),
        "median_change_pp": round(float(changes["change_pp"].median()), 4),
        "improved": int((changes["change_pp"] < 0).sum()),
        "worsened": int((changes["change_pp"] > 0).sum()),
        "best": changes.sort_values("change_pp").head(10).to_dict("records"),
        "worst": changes.sort_values("change_pp", ascending=False).head(10).to_dict("records"),
        "all": changes.to_dict("records"),
    }


def convergence(pct: pd.DataFrame) -> dict[str, Any]:
    wide = pct.pivot_table(index=["region_code", "region_name"], columns="year", values="value")
    rows = []
    for (_, _), row in wide.iterrows():
        if 2019 in row and 2024 in row and pd.notna(row[2019]) and pd.notna(row[2024]):
            rows.append((float(row[2019]), float(row[2024] - row[2019])))
    frame = pd.DataFrame(rows, columns=["level_2019", "change_2024"])
    rho, pvalue = stats.spearmanr(frame["level_2019"], frame["change_2024"])
    slope = stats.linregress(frame["level_2019"], frame["change_2024"]).slope
    return {
        "n": len(frame),
        "spearman_rho": round(float(rho), 4),
        "p_value": round(float(pvalue), 6),
        "slope_pp_per_pp": round(float(slope), 4),
    }


def bootstrap_ci(x: np.ndarray, y: np.ndarray, *, iterations: int = 1000) -> tuple[float, float]:
    rng = np.random.default_rng(SEED)
    values = []
    n = len(x)
    for _ in range(iterations):
        index = rng.integers(0, n, n)
        rho = stats.spearmanr(x[index], y[index]).statistic
        if not math.isnan(rho):
            values.append(rho)
    if not values:
        return math.nan, math.nan
    return float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))


def correlation_table(pct: pd.DataFrame) -> list[dict[str, Any]]:
    predictors: dict[str, pd.DataFrame] = {}

    def observe(dataset_key: str, category: str = "", value_name: str = "value") -> None:
        frame = read_sql(
            f"""
            select region_code, year, value::float8 as value, flags
            from core.observation
            where dataset_key = '{dataset_key}' and category = '{category}'
            """
        )
        predictors[value_name if value_name != "value" else dataset_key] = frame

    observe("sanitasi_layak_pct")
    observe("asi_eksklusif_pct")
    observe("imd_pct")
    observe("bblr_pct")
    observe("persalinan_fasyankes_pct")
    observe("anc_visit_pct", category="K4", value_name="anc_k4_pct")

    view_specs = {
        "underweight_pct": (
            "select region_code, year, pct as value, flags from mart.v_underweight_pct"
        ),
        "diare_per_1000": (
            "select region_code, year, per_1000 as value, flags from mart.v_diare_per_1000"
        ),
        "posyandu_active_pct": (
            "select region_code, year, pct_active as value, flags from mart.v_posyandu_active_pct"
        ),
        "fe1_coverage_pct": (
            "select region_code, year, coverage_pct as value, flags "
            "from mart.v_fe_coverage where tablet_type = 'FE1'"
        ),
        "puskesmas_per_10000": (
            "select region_code, year, ratio as value, flags from mart.v_capacity_ratios "
            "where indicator = 'puskesmas_per_10000_balita'"
        ),
        "nakes_gizi_per_10000": (
            "select region_code, year, ratio as value, flags from mart.v_capacity_ratios "
            "where indicator = 'nakes_gizi_per_10000_balita'"
        ),
        "posyandu_aktif_per_10000": (
            "select region_code, year, ratio as value, flags from mart.v_capacity_ratios "
            "where indicator = 'posyandu_aktif_per_10000_balita'"
        ),
    }
    for name, query in view_specs.items():
        predictors[name] = read_sql(query)

    outcome = pct[["region_code", "year", "value", "flags"]].copy()
    results = []
    for name, frame in predictors.items():
        for year in (2024, 2019):
            outcome_year = clean_frame(
                outcome[outcome["year"] == year], drop_target_estimates=True
            )[["region_code", "year", "value"]]
            predictor_year = clean_frame(frame[frame["year"] == year], drop_target_estimates=True)[
                ["region_code", "year", "value"]
            ]
            merged = outcome_year.merge(
                predictor_year, on=["region_code", "year"], suffixes=("_y", "_x")
            )
            if len(merged) < 8:
                continue
            rho, pvalue = stats.spearmanr(merged["value_y"], merged["value_x"])
            low, high = bootstrap_ci(merged["value_y"].to_numpy(), merged["value_x"].to_numpy())
            results.append(
                {
                    "indicator": name,
                    "year": year,
                    "n": len(merged),
                    "rho": round(float(rho), 4),
                    "p_value": round(float(pvalue), 6),
                    "ci_low": round(low, 4),
                    "ci_high": round(high, 4),
                }
            )
    return results


def burden_table(pct: pd.DataFrame) -> dict[str, Any]:
    counts = read_sql(
        """
        select region_code, value::float8 as count
        from core.observation
        where dataset_key = 'stunting_count' and year = 2024 and category = ''
        """
    )
    latest = pct[pct["year"] == 2024][["region_code", "region_name", "value"]].merge(
        counts, on="region_code"
    )
    latest = latest.rename(columns={"value": "pct", "count": "stunting_count"})
    return {
        "top_rate": latest.sort_values("pct", ascending=False).head(10).to_dict("records"),
        "top_burden": latest.sort_values("stunting_count", ascending=False)
        .head(10)
        .to_dict("records"),
        "overlap_top5": sorted(
            set(latest.sort_values("pct", ascending=False).head(5)["region_name"])
            & set(latest.sort_values("stunting_count", ascending=False).head(5)["region_name"])
        ),
    }


def service_tables() -> dict[str, Any]:
    anc = read_sql(
        """
        select o.region_code, r.nama as region_name, o.year, o.category,
               o.value::float8 as value, o.flags
        from core.observation o
        join core.region r on r.kode_kabupaten_kota = o.region_code
        where o.dataset_key = 'anc_visit_pct' and o.year between 2022 and 2024
        """
    )
    anc = clean_frame(anc)
    pivot = anc.pivot_table(
        index=["region_code", "region_name", "year"], columns="category", values="value"
    ).reset_index()
    for column in ("K1", "K4", "K6"):
        if column not in pivot:
            pivot[column] = np.nan
    pivot["gap_k1_k4"] = pivot["K1"] - pivot["K4"]
    pivot["gap_k4_k6"] = pivot["K4"] - pivot["K6"]
    latest = pivot[pivot["year"] == 2024].copy()
    latest = latest.dropna(subset=["K1", "K4", "K6"])
    cascade = {
        "n_2024": len(latest),
        "median_k1": round(float(latest["K1"].median()), 4),
        "median_k4": round(float(latest["K4"].median()), 4),
        "median_k6": round(float(latest["K6"].median()), 4),
        "median_gap_k1_k4": round(float(latest["gap_k1_k4"].median()), 4),
        "median_gap_k4_k6": round(float(latest["gap_k4_k6"].median()), 4),
        "largest_k1_k4": latest.sort_values("gap_k1_k4", ascending=False)
        .head(8)[["region_name", "K1", "K4", "gap_k1_k4"]]
        .to_dict("records"),
    }

    fe = read_sql(
        """
        select region_code, region_name, year, tablet_type, coverage_pct::float8 as coverage,
               flags
        from mart.v_fe_coverage
        where year = 2018
        """
    )
    fe = clean_frame(fe)
    fe_pivot = fe.pivot_table(
        index=["region_code", "region_name"], columns="tablet_type", values="coverage"
    ).reset_index()
    if {"FE1", "FE3"}.issubset(fe_pivot.columns):
        fe_pivot["gap_fe1_fe3"] = fe_pivot["FE1"] - fe_pivot["FE3"]
        fe_summary = {
            "n": len(fe_pivot),
            "median_fe1": round(float(fe_pivot["FE1"].median()), 4),
            "median_fe3": round(float(fe_pivot["FE3"].median()), 4),
            "median_gap": round(float(fe_pivot["gap_fe1_fe3"].median()), 4),
            "largest_gap": fe_pivot.sort_values("gap_fe1_fe3", ascending=False)
            .head(8)[["region_name", "FE1", "FE3", "gap_fe1_fe3"]]
            .to_dict("records"),
        }
    else:
        fe_summary = {"n": 0}

    return {"cascade_2024": cascade, "fe_2018": fe_summary}


def capacity_table() -> dict[str, Any]:
    ratios = read_sql(
        """
        select region_code, region_name, year, indicator, ratio::float8 as ratio, flags
        from mart.v_capacity_ratios where year = 2024
        """
    )
    ratios = clean_frame(ratios)
    return {
        indicator: group.sort_values("ratio").head(8)[["region_name", "ratio"]].to_dict("records")
        for indicator, group in ratios.groupby("indicator")
    }


def shock_table(pct: pd.DataFrame) -> dict[str, Any]:
    wide = pct.pivot_table(index=["region_code", "region_name"], columns="year", values="value")
    changes = (wide[2020] - wide[2019]).dropna()
    return {
        "n": len(changes),
        "median_change_pp": round(float(changes.median()), 4),
        "worsened": int((changes > 0).sum()),
        "improved": int((changes < 0).sum()),
        "change_2021": round(float((wide[2021] - wide[2020]).dropna().median()), 4),
    }


def flag_summary() -> dict[str, int]:
    frame = read_sql("select flags from core.observation")
    counts: dict[str, int] = {}
    for flags in frame["flags"]:
        for flag in flags_of(flags):
            counts[flag] = counts.get(flag, 0) + 1
    return dict(sorted(counts.items()))


def render_markdown(result: dict[str, Any]) -> str:
    lines = [
        "# EDA Fase 3 — Stunting & Gizi Jabar",
        "",
        f"Dibuat: {result['generated_at']}; sumber: database hasil sync 2026-12-12.",
        "Stunting memakai `stunting_pct` resmi; baris ber-flag kualitas dikeluarkan "
        "kecuali dinyatakan lain. n wilayah = 27 (kecuali ditulis).",
        "",
        "## Tren stunting (median, IQR, ketimpangan)",
        "",
        "| Tahun | n | Median | Q1 | Q3 | CV | Gini | P90/P10 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in result["trend"]["yearly"]:
        lines.append(
            f"| {row['year']} | {row['n']} | {row['median']}% | {row['q1']}% | "
            f"{row['q3']}% | {row['cv']} | {row['gini']} | {row['p90_p10']} |"
        )
    lines.extend(
        [
            "",
            "Berbobot balita ditimbang:",
            "",
            "| Tahun | n | Rata-rata berbobot |",
            "|---|---:|---:|",
        ]
    )
    for row in result["trend"]["weighted"]:
        lines.append(f"| {row['year']} | {row['n']} | {row['weighted_mean']}% |")

    changes = result["changes"]
    lines.extend(
        [
            "",
            "## Perubahan 2019 → 2024",
            "",
            f"n={changes['n']}; median perubahan **{changes['median_change_pp']:+.2f} pp**; "
            f"membaik {changes['improved']}, memburuk {changes['worsened']}.",
            "",
            "| Wilayah | 2019 | 2024 | Perubahan (pp) |",
            "|---|---:|---:|---:|",
        ]
    )
    for row in changes["best"][:5]:
        lines.append(
            f"| {row['region_name']} | {row['pct_2019']}% | {row['pct_2024']}% | "
            f"{row['change_pp']:+.2f} |"
        )
    lines.append("| … | | | |")
    for row in changes["worst"][:5]:
        lines.append(
            f"| {row['region_name']} | {row['pct_2019']}% | {row['pct_2024']}% | "
            f"{row['change_pp']:+.2f} |"
        )

    conv = result["convergence"]
    lines.extend(
        [
            "",
            "## Konvergensi 2019 → 2024",
            "",
            f"n={conv['n']}; Spearman level awal vs perubahan = **{conv['spearman_rho']}** "
            f"(p={conv['p_value']}); slope OLS {conv['slope_pp_per_pp']} pp/pp.",
        ]
    )

    lines.extend(
        [
            "",
            "## Korelasi stunting dengan determinan (Spearman)",
            "",
            "| Indikator | Tahun | n | rho | 95% CI bootstrap | p |",
            "|---|---:|---:|---:|---|---:|",
        ]
    )
    for row in result["correlations"]:
        lines.append(
            f"| {row['indicator']} | {row['year']} | {row['n']} | {row['rho']} | "
            f"[{row['ci_low']}, {row['ci_high']}] | {row['p_value']} |"
        )

    burden = result["burden"]
    lines.extend(
        [
            "",
            "## Beban vs tingkat (2024)",
            "",
            "| Wilayah | Stunting % | Jumlah stunting |",
            "|---|---:|---:|",
        ]
    )
    for row in burden["top_rate"][:8]:
        lines.append(f"| {row['region_name']} | {row['pct']}% | {row['stunting_count']:.0f} |")
    lines.append(
        "- Wilayah yang masuk top-5 tingkat **dan** top-5 beban: "
        + (", ".join(burden["overlap_top5"]) or "tidak ada")
        + "."
    )

    cascade = result["services"]["cascade_2024"]
    lines.extend(
        [
            "",
            "## Layanan ibu hamil (2024)",
            "",
            f"n={cascade['n_2024']}; median K1 {cascade['median_k1']}%, K4 "
            f"{cascade['median_k4']}%, K6 {cascade['median_k6']}%; gap K1-K4 "
            f"{cascade['median_gap_k1_k4']} pp, K4-K6 {cascade['median_gap_k4_k6']} pp.",
            "",
            "| Wilayah | K1 | K4 | K1-K4 (pp) |",
            "|---|---:|---:|---:|",
        ]
    )
    for row in cascade["largest_k1_k4"]:
        lines.append(
            f"| {row['region_name']} | {row['K1']}% | {row['K4']}% | {row['gap_k1_k4']:+.2f} |"
        )

    fe = result["services"]["fe_2018"]
    lines.extend(["", "## Tablet Fe (2018)", ""])
    if fe.get("n"):
        lines.append(
            f"n={fe['n']}; median FE1 {fe['median_fe1']}%, FE3 {fe['median_fe3']}%, "
            f"gap {fe['median_gap']} pp."
        )
    else:
        lines.append("Data FE1/FE3 lengkap tidak tersedia untuk 2018.")

    shock = result["shock"]
    lines.extend(
        [
            "",
            "## Guncangan 2019 → 2020",
            "",
            f"n={shock['n']}; median perubahan stunting {shock['median_change_pp']:+.2f} pp; "
            f"memburuk {shock['worsened']}, membaik {shock['improved']}; "
            f"median perubahan 2020→2021 {shock['change_2021']:+.2f} pp.",
            "",
            "## Flag kualitas",
            "",
            "| Flag | Baris |",
            "|---|---:|",
        ]
    )
    for flag, count in result["flags"].items():
        lines.append(f"| {flag} | {count} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    from datetime import UTC, datetime

    trend = trend_tables()
    result = {
        "generated_at": datetime.now(UTC).isoformat(),
        "trend": {"yearly": trend["yearly"], "weighted": trend["weighted"]},
        "changes": change_tables(trend["pct"]),
        "convergence": convergence(trend["pct"]),
        "correlations": correlation_table(trend["pct"]),
        "burden": burden_table(trend["pct"]),
        "services": service_tables(),
        "capacity": capacity_table(),
        "shock": shock_table(trend["pct"]),
        "flags": flag_summary(),
    }
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.write_text(render_markdown(result), encoding="utf-8")
    args.output_json.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, default=float),
        encoding="utf-8",
    )
    logger.info("Wrote %s and %s", args.output_md, args.output_json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
