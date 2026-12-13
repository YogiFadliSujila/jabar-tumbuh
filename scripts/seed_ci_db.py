"""Seed a small, synthetic database for CI contract tests.

Only used in CI (``CI=true``) or with ``ALLOW_CI_SEED=1``. It never touches
production data and is intentionally not a copy of Galura. The values are
chosen to satisfy contract-test invariants (27 regions, 2014 trend, 160
consistency pairs, 9 validated insights, etc.).
"""

from __future__ import annotations

import os
from datetime import UTC, datetime

from sqlalchemy import create_engine, text

DSN = os.environ.get("TEST_DATABASE_URL") or os.environ.get("DATABASE_URL")
if not DSN:
    raise SystemExit("TEST_DATABASE_URL or DATABASE_URL is required")
if os.environ.get("CI") != "true" and os.environ.get("ALLOW_CI_SEED") != "1":
    raise SystemExit("refusing to seed: set CI=true or ALLOW_CI_SEED=1")

engine = create_engine(DSN)
now = datetime.now(UTC)

with engine.begin() as connection:
    regions = [
        row[0]
        for row in connection.execute(
            text("select kode_kabupaten_kota from core.region order by 1")
        )
    ]
    if len(regions) != 27:
        raise SystemExit(f"expected 27 regions, got {len(regions)}")
    connection.execute(text("delete from core.observation"))
    connection.execute(text("delete from mart.insight"))

    def insert(
        dataset: str,
        year: int,
        category: str,
        value: float,
        flags: list[str] | None = None,
    ) -> None:
        connection.execute(
            text(
                """
                insert into core.observation
                  (dataset_key, region_code, year, category, value, unit, flags, source_row_id)
                values (:dataset, :region, :year, :category, :value, null, :flags, null)
                """
            ),
            [
                {
                    "dataset": dataset,
                    "region": region,
                    "year": year,
                    "category": category,
                    "value": value,
                    "flags": flags or [],
                }
                for region in regions
            ],
        )

    for year in range(2014, 2025):
        if year == 2014:
            for index, region in enumerate(regions):
                connection.execute(
                    text(
                        "insert into core.observation "
                        "(dataset_key, region_code, year, category, value, flags) "
                        "values ('stunting_pct', :region, :year, '', :value, :flags)"
                    ),
                    {
                        "region": region,
                        "year": year,
                        "value": 0 if index < 2 else 5.0,
                        "flags": ["suspect_zero"] if index < 2 else [],
                    },
                )
        else:
            insert("stunting_pct", year, "", 5.0)
        insert("stunting_count", year, "", 500.0)

    for year in range(2019, 2025):
        insert("balita_ditimbang_count", year, "", 10_000.0)
    # One deliberate series break: the reported percentage falls to 1.5 in 2023
    # while the synthetic denominator stays at 10,000. 2024 (1.55) is a new
    # level, not a rebound, so it tests the one-year carry without creating a
    # second break.
    connection.execute(
        text(
            "update core.observation set value = 1.5 "
            "where dataset_key = 'stunting_pct' and year = 2023 "
            "and region_code = :region"
        ),
        {"region": regions[5]},
    )
    connection.execute(
        text(
            "update core.observation set value = 1.55 "
            "where dataset_key = 'stunting_pct' and year = 2024 "
            "and region_code = :region"
        ),
        {"region": regions[5]},
    )
    # Two implausible denominators in 2021; the consistency endpoint must exclude them.
    for region, value in ((regions[0], 62.0), (regions[1], 142.0)):
        connection.execute(
            text(
                "update core.observation set value = :value, "
                "flags = array['bad_denominator','denominator_volatility'] "
                "where dataset_key = 'balita_ditimbang_count' "
                "and year = 2021 and region_code = :region"
            ),
            {"value": value, "region": region},
        )

    # BBLR 2023: 20 values + 7 unavailable zeros.
    for index, region in enumerate(regions):
        connection.execute(
            text(
                "insert into core.observation "
                "(dataset_key, region_code, year, category, value, flags) "
                "values ('bblr_pct', :region, 2023, '', :value, :flags)"
            ),
            {
                "region": region,
                "value": 0 if index < 7 else 3.0,
                "flags": ["suspect_zero"] if index < 7 else [],
            },
        )

    insert("sanitasi_layak_pct", 2024, "", 95.78)
    connection.execute(
        text(
            "insert into core.observation "
            "(dataset_key, region_code, year, category, value, flags) "
            "select 'sanitasi_layak_pct', kode_kabupaten_kota, 2025, '', 100, "
            "array['ceiling_100'] from core.region"
        )
    )
    insert("underweight_bbu_count", 2019, "", 500.0)
    insert("underweight_bbu_count", 2024, "", 500.0)
    insert("puskesmas_count", 2024, "", 10.0)
    insert("nakes_gizi_count", 2024, "", 5.0)
    insert("posyandu_count", 2024, "", 100.0)
    insert("posyandu_aktif_count", 2024, "", 90.0)
    insert("bidan_count", 2024, "", 20.0)
    insert("persalinan_fasyankes_pct", 2024, "", 90.0)
    insert("bayi_lahir_count", 2023, "", 10_000.0)
    for category in ("K1", "K4", "K6"):
        insert("anc_visit_pct", 2024, category, 90.0)
    connection.execute(
        text(
            "update core.observation set value = 105, "
            "flags = array['over_100_target_estimate'] "
            "where dataset_key = 'anc_visit_pct' and year = 2024 "
            "and category = 'K1' and region_code = :region"
        ),
        {"region": regions[0]},
    )
    for category in ("FE1", "FE3"):
        insert("tablet_fe_by_type", 2018, category, 90.0)

    insight_rows = [
        ("INS-001", "Synthetic trend", "Synthetic CI insight", "validated", "C01"),
        ("INS-002", "Synthetic inequality", "Synthetic CI insight", "validated", "C04"),
        ("INS-003", "Synthetic shock", "Synthetic CI insight", "validated", "C20"),
        ("INS-004", "Synthetic divergence", "Synthetic CI insight", "validated", "C03"),
        ("INS-005", "Synthetic burden", "Synthetic CI insight", "validated", "C08"),
        (
            "INS-006",
            "Synthetic underweight",
            "Synthetic CI insight",
            "validated",
            "C13",
        ),
        ("INS-007", "Synthetic BBLR", "Synthetic CI insight", "candidate", "C11"),
        ("INS-008", "Synthetic sanitation", "Synthetic CI insight", "candidate", "C10"),
        ("INS-009", "Synthetic ANC", "Synthetic CI insight", "candidate", "C17"),
        ("INS-010", "Synthetic Fe", "Synthetic CI insight", "validated", "C16"),
        ("INS-011", "Synthetic capacity", "Synthetic CI insight", "candidate", "C19"),
        ("INS-012", "Synthetic cascade", "Synthetic CI insight", "validated", "C15"),
        ("INS-015", "Synthetic quality", "Synthetic CI insight", "validated", "C06"),
    ]
    for insight_id, title, statement, status, chart_id in insight_rows:
        connection.execute(
            text(
                """
                insert into mart.insight (
                  id, title, statement, evidence, method, n_obs, confidence,
                  chart_id, status, data_version, computed_at
                ) values (
                  :id, :title, :statement, '{}'::jsonb, 'synthetic CI', 1, 'low',
                  :chart, :status, 1, :now
                )
                """
            ),
            {
                "id": insight_id,
                "title": title,
                "statement": statement,
                "chart": chart_id,
                "status": status,
                "now": now,
            },
        )

print("seeded synthetic CI database", len(regions), "regions")
