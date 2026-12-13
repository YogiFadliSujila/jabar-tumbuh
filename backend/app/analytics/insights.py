"""Compute validated insights and persist them into ``mart.insight``.

Run locally/CI after a sync:
    python -m app.analytics.insights

Numbers come from the database; titles/statements follow ``agent/INSIGHT_LOG.md``.
"""

from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from sqlalchemy import Engine, text

from app.core.config import get_settings
from app.db.database import get_engine

logger = logging.getLogger(__name__)
EXCLUDE = {
    "suspect_zero",
    "negative",
    "bad_denominator",
    "denominator_volatility",
    "over_100_invalid",
    "ceiling_100",
}


@dataclass(frozen=True)
class InsightRecord:
    id: str
    title: str
    statement: str
    evidence: dict[str, Any]
    method: str
    n_obs: int | None
    confidence: str
    chart_id: str | None
    status: str = "validated"


def read(engine: Engine, query: str) -> pd.DataFrame:
    return pd.read_sql(query, engine)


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


def pct_data(engine: Engine) -> pd.DataFrame:
    frame = read(
        engine,
        "select region_code, year, value::float8 value, flags from core.observation "
        "where dataset_key='stunting_pct' and category=''",
    )
    return clean(frame)


def yearly_stats(pct: pd.DataFrame) -> dict[int, dict[str, float]]:
    result = {}
    for year, group in pct.groupby("year"):
        values = group["value"].tolist()
        p10, p90 = np.percentile(values, [10, 90])
        result[int(year)] = {
            "median": round(float(np.median(values)), 4),
            "cv": round(float(np.std(values, ddof=1) / np.mean(values)), 4),
            "gini": round(gini(values), 4),
            "p90_p10": round(float(p90 / p10), 4) if p10 else math.nan,
        }
    return result


def _effect_label(rho: float) -> str:
    magnitude = abs(rho)
    if magnitude < 0.2:
        return "lemah"
    if magnitude < 0.4:
        return "sedang"
    return "kuat"


def _effect_note(rho: float, ci_low: float | None, ci_high: float | None) -> str:
    label = _effect_label(rho)
    if ci_low is None or ci_high is None:
        return f"{label}; CI belum tersedia"
    width = ci_high - ci_low
    return f"{label}; CI lebar {width:.2f}" if width > 0.3 else label


def _two_way_rho(frame: pd.DataFrame, *, region_column: str = "region_code") -> float:
    grand_y = frame["value_y"].mean()
    grand_x = frame["value_x"].mean()
    y_two = (
        frame["value_y"]
        - frame.groupby(region_column)["value_y"].transform("mean")
        - frame.groupby("year")["value_y"].transform("mean")
        + grand_y
    )
    x_two = (
        frame["value_x"]
        - frame.groupby(region_column)["value_x"].transform("mean")
        - frame.groupby("year")["value_x"].transform("mean")
        + grand_x
    )
    return float(stats.spearmanr(y_two, x_two).statistic)


def _cluster_bootstrap(frame: pd.DataFrame, *, reps: int, seed: int) -> tuple[float, float] | None:
    regions = np.array(sorted(frame["region_code"].unique()))
    if len(regions) < 3:
        return None
    rng = np.random.default_rng(seed)
    values: list[float] = []
    for _ in range(reps):
        sample = rng.choice(regions, size=len(regions), replace=True)
        parts = []
        for index, region_code in enumerate(sample):
            part = frame[frame["region_code"] == region_code].copy()
            part["boot_region"] = index
            parts.append(part)
        boot = pd.concat(parts, ignore_index=True)
        rho = _two_way_rho(boot, region_column="boot_region")
        if math.isfinite(rho):
            values.append(rho)
    if len(values) < max(20, reps // 2):
        return None
    low, high = np.percentile(values, [2.5, 97.5])
    return round(float(low), 4), round(float(high), 4)


def panel_stats(engine: Engine, pct: pd.DataFrame, query: str) -> dict[str, Any]:
    predictor = clean(read(engine, query))
    merged = pct.merge(predictor, on=["region_code", "year"], suffixes=("_y", "_x")).dropna()
    if len(merged) < 20:
        return {"n": len(merged)}
    pooled = stats.spearmanr(merged["value_y"], merged["value_x"])
    two_way = _two_way_rho(merged)
    settings = get_settings()
    ci = _cluster_bootstrap(merged, reps=settings.bootstrap_reps, seed=settings.bootstrap_seed)
    ci_low, ci_high = ci if ci is not None else (None, None)
    return {
        "n": len(merged),
        "n_regions": int(merged["region_code"].nunique()),
        "pooled_rho": round(float(pooled.statistic), 4),
        "twoway_rho": round(two_way, 4),
        "ci95_low": ci_low,
        "ci95_high": ci_high,
        "ci_width": round(ci_high - ci_low, 4)
        if ci_low is not None and ci_high is not None
        else None,
        "bootstrap_reps": settings.bootstrap_reps,
        "effect": _effect_label(two_way),
        "effect_note": _effect_note(two_way, ci_low, ci_high),
    }


def build_insights(engine: Engine) -> list[InsightRecord]:
    pct = pct_data(engine)
    yearly = yearly_stats(pct)
    wide = pct.pivot_table(index="region_code", columns="year", values="value")
    changes = (wide[2024] - wide[2019]).dropna()
    improved = int((changes < 0).sum())
    worsened = int((changes > 0).sum())

    count = read(
        engine,
        "select region_code, year, value::float8 value from core.observation "
        "where dataset_key='stunting_count' and category=''",
    )
    weighed = clean(
        read(
            engine,
            "select region_code, year, value::float8 value, flags from core.observation "
            "where dataset_key='balita_ditimbang_count' and category=''",
        )
    )
    count_wide = count.pivot_table(index="region_code", columns="year", values="value")
    weighed_wide = weighed.pivot_table(index="region_code", columns="year", values="value")
    shock = pd.DataFrame(
        {
            "d_pct": (wide[2020] - wide[2019]).dropna(),
            "d_count": (count_wide[2020] - count_wide[2019]).dropna(),
            "d_weighed": (weighed_wide[2020] - weighed_wide[2019]).dropna(),
        }
    ).dropna()

    latest = read(
        engine,
        "select o.region_code, r.nama region_name, o.value::float8 pct "
        "from core.observation o join core.region r on r.kode_kabupaten_kota=o.region_code "
        "where o.dataset_key='stunting_pct' and o.year=2024 and o.category=''",
    )
    latest_count = read(
        engine,
        "select region_code, value::float8 count from core.observation "
        "where dataset_key='stunting_count' and year=2024 and category=''",
    )
    burden = latest.merge(latest_count, on="region_code")
    top_rate = set(burden.sort_values("pct", ascending=False).head(5)["region_name"])
    top_burden = set(burden.sort_values("count", ascending=False).head(5)["region_name"])

    underweight = panel_stats(
        engine,
        pct,
        "select region_code, year, pct::float8 value, flags from mart.v_underweight_pct",
    )
    bblr = panel_stats(
        engine,
        pct,
        "select region_code, year, value::float8 value, flags from core.observation "
        "where dataset_key='bblr_pct' and category=''",
    )
    sanitation = panel_stats(
        engine,
        pct,
        "select region_code, year, value::float8 value, flags from core.observation "
        "where dataset_key='sanitasi_layak_pct' and category=''",
    )
    anc = panel_stats(
        engine,
        pct,
        "select region_code, year, value::float8 value, flags from core.observation "
        "where dataset_key='anc_visit_pct' and category='K4'",
    )
    persalinan = panel_stats(
        engine,
        pct,
        "select region_code, year, value::float8 value, flags from core.observation "
        "where dataset_key='persalinan_fasyankes_pct' and category=''",
    )
    puskesmas = panel_stats(
        engine,
        pct,
        "select region_code, year, ratio::float8 value, flags from mart.v_capacity_ratios "
        "where indicator='puskesmas_per_10000_balita'",
    )

    fe = read(
        engine,
        "select region_code, year, tablet_type, coverage_pct::float8 coverage, flags "
        "from mart.v_fe_coverage where year=2018",
    )
    fe_pivot = fe.pivot_table(index="region_code", columns="tablet_type", values="coverage")
    fe_gap = (fe_pivot["FE1"] - fe_pivot["FE3"]).dropna()
    cascade = read(
        engine,
        "select region_code, category, value::float8 value, flags from core.observation "
        "where dataset_key='anc_visit_pct' and year=2024",
    )
    cascade_pivot = cascade.pivot_table(index="region_code", columns="category", values="value")
    gap_k1_k4 = (cascade_pivot["K1"] - cascade_pivot["K4"]).dropna()
    cascade_clean = cascade[
        ~cascade["flags"].apply(
            lambda value: bool(flags_of(value) & (EXCLUDE | {"over_100_target_estimate"}))
        )
    ].copy()
    cascade_clean_pivot = cascade_clean.pivot_table(
        index="region_code", columns="category", values="value"
    )
    gap_k1_k4_clean = (cascade_clean_pivot["K1"] - cascade_clean_pivot["K4"]).dropna()

    flags = read(engine, "select flags from core.observation")
    flag_counts: dict[str, int] = {}
    for value in flags["flags"]:
        for flag in flags_of(value):
            flag_counts[flag] = flag_counts.get(flag, 0) + 1

    return [
        InsightRecord(
            id="INS-001",
            title="Median stunting turun 4,02 poin persen (2019-2024), tetapi tidak seragam",
            statement=(
                f"Median {yearly[2019]['median']}% → {yearly[2024]['median']}%; "
                f"{improved}/27 membaik, {worsened}/27 memburuk."
            ),
            evidence={
                "median_2019": yearly[2019]["median"],
                "median_2024": yearly[2024]["median"],
                "change_pp": round(yearly[2024]["median"] - yearly[2019]["median"], 4),
                "improved": improved,
                "worsened": worsened,
                "n": len(changes),
            },
            method="Median per tahun; perubahan 2019→2024; baris ber-flag dikeluarkan.",
            n_obs=len(changes),
            confidence="high",
            chart_id="C01",
        ),
        InsightRecord(
            id="INS-002",
            title="Ketimpangan relatif melebar saat median stunting turun",
            statement=(
                f"CV {yearly[2019]['cv']} → {yearly[2024]['cv']}; Gini "
                f"{yearly[2019]['gini']} → {yearly[2024]['gini']}; P90/P10 "
                f"{yearly[2019]['p90_p10']} → {yearly[2024]['p90_p10']}."
            ),
            evidence={
                "2019": yearly[2019],
                "2024": yearly[2024],
            },
            method="CV, Gini, P90/P10 per tahun; n=27.",
            n_obs=27,
            confidence="high",
            chart_id="C04",
        ),
        InsightRecord(
            id="INS-003",
            title=(
                "Lonjakan stunting 2020 sejalan dengan kenaikan jumlah kasus, "
                "bukan penurunan penimbangan"
            ),
            statement=(
                f"Median Δpct {shock['d_pct'].median():+.2f} pp; "
                f"{(shock['d_pct'] > 0).sum()}/27 memburuk; median Δcount "
                f"{shock['d_count'].median():+.0f}; median Δditimbang "
                f"{shock['d_weighed'].median():+.0f}."
            ),
            evidence={
                "median_d_pct_pp": round(float(shock["d_pct"].median()), 4),
                "worsened": int((shock["d_pct"] > 0).sum()),
                "median_d_count": round(float(shock["d_count"].median()), 1),
                "median_d_weighed": round(float(shock["d_weighed"].median()), 1),
                "rho_count_pct": round(
                    float(stats.spearmanr(shock["d_count"], shock["d_pct"]).statistic), 4
                ),
                "rho_weighed_pct": round(
                    float(stats.spearmanr(shock["d_weighed"], shock["d_pct"]).statistic), 4
                ),
            },
            method=(
                "Median perubahan per wilayah 2019-2020; Spearman perubahan "
                "count/pct dan weighed/pct."
            ),
            n_obs=len(shock),
            confidence="high",
            chart_id="C20",
        ),
        InsightRecord(
            id="INS-004",
            title="Arah perubahan daerah sangat divergen: 6 wilayah memburuk saat 21 membaik",
            statement=(
                f"Median perubahan {changes.median():+.2f} pp; terbaik "
                f"{changes.min():+.2f} pp, terburuk {changes.max():+.2f} pp."
            ),
            evidence={
                "median_change_pp": round(float(changes.median()), 4),
                "improved": improved,
                "worsened": worsened,
                "best_region_code": int(changes.idxmin()),
                "best_change_pp": round(float(changes.min()), 4),
                "worst_region_code": int(changes.idxmax()),
                "worst_change_pp": round(float(changes.max()), 4),
            },
            method="Selisih 2019→2024 per wilayah; n=27.",
            n_obs=len(changes),
            confidence="high",
            chart_id="C03",
        ),
        InsightRecord(
            id="INS-005",
            title="Tingkat dan beban stunting menunjuk daerah berbeda",
            statement=(
                f"Top-5 tingkat dan top-5 beban: "
                f"{', '.join(sorted(top_rate & top_burden)) or 'tidak ada'}."
            ),
            evidence={
                "top_rate": sorted(top_rate),
                "top_burden": sorted(top_burden),
                "overlap": sorted(top_rate & top_burden),
            },
            method="Peringkat persen dan jumlah stunting 2024; irisan top-5.",
            n_obs=len(burden),
            confidence="high",
            chart_id="C08",
        ),
        InsightRecord(
            id="INS-006",
            title="Underweight dan stunting bergerak bersama, bukan hubungan independen",
            statement=(
                f"Pooled rho {underweight['pooled_rho']}; two-way "
                f"{underweight['twoway_rho']} dengan 95% CI bootstrap per wilayah "
                f"[{underweight['ci95_low']}, {underweight['ci95_high']}] "
                f"(efek {underweight['effect_note']}; n={underweight['n']}; "
                f"{underweight['n_regions']} wilayah)."
            ),
            evidence=underweight,
            method=(
                "Spearman pooled & two-way (wilayah+tahun); cluster bootstrap per wilayah "
                f"{underweight['bootstrap_reps']} ulangan; tanpa p-value."
            ),
            n_obs=underweight.get("n"),
            confidence="medium",
            chart_id="C13",
            status=(
                "validated"
                if underweight.get("ci95_low") is not None
                and (underweight["ci95_low"] > 0 or underweight["ci95_high"] < 0)
                else "candidate"
            ),
        ),
        InsightRecord(
            id="INS-007",
            title="Asosiasi BBLR dengan stunting hilang setelah kontrol wilayah dan tahun",
            statement=(
                f"Pooled rho {bblr['pooled_rho']}; two-way {bblr['twoway_rho']} "
                f"dengan 95% CI bootstrap per wilayah "
                f"[{bblr['ci95_low']}, {bblr['ci95_high']}] "
                f"(efek {bblr['effect_note']}; n={bblr['n']}; {bblr['n_regions']} wilayah); "
                "asosiasi tidak terdeteksi."
            ),
            evidence=bblr,
            method=(
                "Spearman pooled & two-way; cluster bootstrap per wilayah "
                f"{bblr['bootstrap_reps']} ulangan; tanpa p-value."
            ),
            n_obs=bblr.get("n"),
            confidence="low",
            chart_id="C11",
            status="candidate",
        ),
        InsightRecord(
            id="INS-008",
            title="Tidak ada asosiasi sanitasi-stunting yang bertahan setelah kontrol tahun",
            statement=(
                f"Pooled rho {sanitation['pooled_rho']}; two-way "
                f"{sanitation['twoway_rho']} dengan 95% CI bootstrap per wilayah "
                f"[{sanitation['ci95_low']}, {sanitation['ci95_high']}] "
                f"(efek {sanitation['effect_note']}; n={sanitation['n']}; "
                f"{sanitation['n_regions']} wilayah); asosiasi tidak terdeteksi."
            ),
            evidence=sanitation,
            method=(
                "Spearman pooled & two-way (wilayah+tahun); cluster bootstrap per wilayah "
                f"{sanitation['bootstrap_reps']} ulangan; tanpa p-value."
            ),
            n_obs=sanitation.get("n"),
            confidence="low",
            chart_id="C10",
            status="candidate",
        ),
        InsightRecord(
            id="INS-009",
            title=(
                "Cakupan ANC K4 dan persalinan fasyankes tidak berkorelasi robust dengan stunting"
            ),
            statement=(
                f"ANC K4 two-way {anc['twoway_rho']} "
                f"[95% CI {anc['ci95_low']}, {anc['ci95_high']}]; persalinan "
                f"{persalinan['twoway_rho']} "
                f"[95% CI {persalinan['ci95_low']}, {persalinan['ci95_high']}]; "
                "keduanya tidak terdeteksi."
            ),
            evidence={"anc_k4": anc, "persalinan": persalinan},
            method=(
                "Spearman two-way (wilayah+tahun); cluster bootstrap per wilayah "
                f"{anc['bootstrap_reps']} ulangan; tanpa p-value."
            ),
            n_obs=anc.get("n"),
            confidence="low",
            chart_id="C17",
            status="candidate",
        ),
        InsightRecord(
            id="INS-010",
            title=(
                f"Cakupan tablet Fe1 lebih tinggi dari Fe3 dengan gap median "
                f"{fe_gap.median():.2f} poin persen"
            ),
            statement=(
                f"Median FE1 {fe_pivot['FE1'].median():.2f}%, FE3 "
                f"{fe_pivot['FE3'].median():.2f}%, gap {fe_gap.median():.2f} pp."
            ),
            evidence={
                "n": len(fe_gap),
                "median_fe1": round(float(fe_pivot["FE1"].median()), 4),
                "median_fe3": round(float(fe_pivot["FE3"].median()), 4),
                "median_gap": round(float(fe_gap.median()), 4),
                "fe3_above_fe1": int((fe_gap < 0).sum()),
            },
            method="Median cakupan FE1/FE3 2018; gap per wilayah.",
            n_obs=len(fe_gap),
            confidence="high",
            chart_id="C16",
        ),
        InsightRecord(
            id="INS-011",
            title=(
                "Rasio puskesmas per 10.000 balita tidak menunjukkan "
                "kapasitas rendah = stunting tinggi"
            ),
            statement=(
                f"Pooled rho {puskesmas['pooled_rho']}; two-way "
                f"{puskesmas['twoway_rho']} dengan 95% CI bootstrap per wilayah "
                f"[{puskesmas['ci95_low']}, {puskesmas['ci95_high']}] "
                f"(efek {puskesmas['effect_note']}; n={puskesmas['n']}; "
                f"{puskesmas['n_regions']} wilayah); asosiasi tidak terdeteksi."
            ),
            evidence=puskesmas,
            method=(
                "Spearman pooled & two-way; cluster bootstrap per wilayah "
                f"{puskesmas['bootstrap_reps']} ulangan; tanpa p-value."
            ),
            n_obs=puskesmas.get("n"),
            confidence="low",
            chart_id="C19",
            status="candidate",
        ),
        InsightRecord(
            id="INS-012",
            title=(
                "Kebocoran cascade ANC kecil di median 2024, tetapi bervariasi "
                "hingga 5,2 poin persen"
            ),
            statement=(
                f"Median K1 {cascade_pivot['K1'].median():.2f}%, K4 "
                f"{cascade_pivot['K4'].median():.2f}%, K6 "
                f"{cascade_pivot['K6'].median():.2f}%; gap K1-K4 median "
                f"{gap_k1_k4.median():.2f} pp (semua nilai); tanpa nilai >100% "
                f"{gap_k1_k4_clean.median():.2f} pp (n={len(gap_k1_k4_clean)})."
            ),
            evidence={
                "n": len(gap_k1_k4),
                "median_gap_k1_k4": round(float(gap_k1_k4.median()), 4),
                "max_gap_k1_k4": round(float(gap_k1_k4.max()), 4),
                "n_clean": len(gap_k1_k4_clean),
                "median_gap_k1_k4_clean": round(float(gap_k1_k4_clean.median()), 4),
            },
            method=(
                "Median K1/K4/K6 dan gap per wilayah, 2024; semua nilai dan "
                "sensitivitas tanpa over_100_target_estimate."
            ),
            n_obs=len(gap_k1_k4),
            confidence="medium",
            chart_id="C15",
        ),
        InsightRecord(
            id="INS-015",
            title="Kualitas data membatasi analisis: 27 nol mencurigakan dan 173 persentase >100%",
            statement=(
                "Flag: "
                + ", ".join(f"{key}={value}" for key, value in sorted(flag_counts.items()))
                + "."
            ),
            evidence={"flags": flag_counts, "rows": len(flags)},
            method="Hitung baris per flag di core.observation.",
            n_obs=len(flags),
            confidence="high",
            chart_id="C06",
        ),
    ]


def upsert_insights(engine: Engine, records: list[InsightRecord]) -> int:
    with engine.begin() as connection:
        data_version = connection.execute(
            text("select coalesce(max(id), 0) from meta.sync_run where status = 'success'")
        ).scalar_one()
        for record in records:
            connection.execute(
                text(
                    """
                    insert into mart.insight (
                      id, title, statement, evidence, method, n_obs, confidence,
                      chart_id, status, data_version, computed_at
                    ) values (
                      :id, :title, :statement, cast(:evidence as jsonb), :method,
                      :n_obs, :confidence, :chart_id, :status, :data_version, now()
                    )
                    on conflict (id) do update set
                      title = excluded.title,
                      statement = excluded.statement,
                      evidence = excluded.evidence,
                      method = excluded.method,
                      n_obs = excluded.n_obs,
                      confidence = excluded.confidence,
                      chart_id = excluded.chart_id,
                      status = excluded.status,
                      data_version = excluded.data_version,
                      computed_at = now()
                    """
                ),
                {
                    "id": record.id,
                    "title": record.title,
                    "statement": record.statement,
                    "evidence": json.dumps(record.evidence, ensure_ascii=False),
                    "method": record.method,
                    "n_obs": record.n_obs,
                    "confidence": record.confidence,
                    "chart_id": record.chart_id,
                    "status": record.status,
                    "data_version": data_version,
                },
            )
    return len(records)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    engine = get_engine()
    records = build_insights(engine)
    count = upsert_insights(engine, records)
    logger.info("Upserted %d insights into mart.insight", count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
