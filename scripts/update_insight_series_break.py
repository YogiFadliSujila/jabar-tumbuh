"""Update insight text after the 2026-12-13 series-break/survey review.

One-off content update for ``mart.insight``; it does not change schema or values.
Run ``--dry-run`` first, then ``--apply`` with ``ALLOW_INSIGHT_UPDATE=1``.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_settings  # noqa: E402

UPDATES = {
    "INS-001": {
        "title": "Median stunting turun 4,02 poin persen (2019-2024), tetapi tidak seragam",
        "statement": (
            "Median 7,60% -> 3,58%; 15/18 wilayah tanpa patahan membaik dan 3 memburuk; "
            "9 wilayah dikecualikan dari judul karena patahan deret. 2024 diduga undercount."
        ),
    },
    "INS-004": {
        "title": "Setelah patahan deret dikecualikan, 15 wilayah membaik dan 3 memburuk",
        "statement": (
            "12 peristiwa patahan di 9 wilayah; median 18 wilayah tanpa patahan -2,09 pp. "
            "Terbaik Pangandaran -19,72 pp; terburuk Kota Bandung +2,32 pp. "
            "Garut dan Kota Tasikmalaya tidak dipakai untuk judul karena patahan."
        ),
    },
    "INS-005": {
        "title": "Tingkat dan beban stunting menunjuk daerah berbeda, dengan catatan patahan deret",
        "statement": (
            "Top-5 tingkat dan top-5 beban: Kab. Garut, Kab. Sukabumi, Kab. Tasikmalaya. "
            "Kota Tasikmalaya, Garut, dan Bandung ber-patahan; Bogor 2024 adalah level "
            "sesudah patahan 2022->2023, bukan penurunan nyata."
        ),
    },
    "INS-006": {
        "title": "Underweight dan stunting sejalan, tetapi G8 adalah konteks bukan determinan",
        "statement": (
            "Pooled rho 0,6759; two-way 0,3675 dengan 95% CI [0,2049; 0,5343] "
            "(efek sedang; n=160; 27 wilayah). Residual 2024 |z|>=1,5: Garut +2,34 dan "
            "Kota Tasikmalaya +2,30 di atas pola; Kota Banjar -1,74 dan Kota Cimahi -1,55 "
            "di bawah pola. Konteks, bukan sebab-akibat."
        ),
    },
    "INS-015": {
        "title": "Kualitas data membatasi analisis: 27 nol mencurigakan dan 173 persentase >100%",
        "statement": (
            "Flag: bad_denominator=2, ceiling_100=27, denominator_volatility=4, "
            "number_format_repaired=4, over_100_target_estimate=173, suspect_zero=27; "
            "series_break=12 (diagnostik, nilai tidak dihapus)."
        ),
    },
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write the updates")
    args = parser.parse_args()
    if not args.apply:
        for insight_id, payload in UPDATES.items():
            print(f"{insight_id}: {payload['title']}")
        print("dry-run only; pass --apply to write")
        return 0
    if os.environ.get("ALLOW_INSIGHT_UPDATE") != "1":
        print("refusing to write: set ALLOW_INSIGHT_UPDATE=1", file=sys.stderr)
        return 2
    settings = get_settings()
    if not settings.database_url:
        print("DATABASE_URL is required", file=sys.stderr)
        return 2
    engine = create_engine(settings.database_url, connect_args={"prepare_threshold": None})
    with engine.begin() as connection:
        for insight_id, payload in UPDATES.items():
            result = connection.execute(
                text(
                    "update mart.insight set title = :title, statement = :statement, "
                    "computed_at = now() where id = :id"
                ),
                {"id": insight_id, **payload},
            )
            print(f"{insight_id}: {result.rowcount} row(s)")
    engine.dispose()
    print("updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
