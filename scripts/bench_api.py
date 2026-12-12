#!/usr/bin/env python
"""Small local API benchmark (cache miss vs hit) for T6.2.

Requires the API running at BASE_URL and a synced database.
"""

from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

import httpx

BASE_URL = "http://127.0.0.1:8000"
OUTPUT_MD = Path(__file__).resolve().parents[1] / "notebooks" / "perf_api.md"
OUTPUT_JSON = Path(__file__).resolve().parents[1] / "notebooks" / "perf_api.json"
ENDPOINTS = [
    "/health",
    "/api/v1/meta/datasets",
    "/api/v1/indicators/stunting_pct/summary?year=2024",
    "/api/v1/analytics/yearly-change?from=2019&to=2024",
    "/api/v1/insights?status=validated",
]


def main() -> int:
    rows = []
    with httpx.Client(base_url=BASE_URL, timeout=30) as client:
        for path in ENDPOINTS:
            times = []
            cache_values = []
            for _ in range(3):
                start = time.perf_counter()
                response = client.get(path)
                elapsed = (time.perf_counter() - start) * 1000
                response.raise_for_status()
                times.append(elapsed)
                cache_values.append(response.headers.get("x-cache", "n/a"))
            rows.append(
                {
                    "path": path,
                    "median_ms": round(statistics.median(times), 2),
                    "min_ms": round(min(times), 2),
                    "max_ms": round(max(times), 2),
                    "cache": cache_values,
                }
            )
    lines = [
        "# Benchmark API lokal",
        "",
        "Tiga permintaan per endpoint; cache memori proses API. Angka bukan patokan produksi.",
        "",
        "| Endpoint | Median (ms) | Min (ms) | Max (ms) | X-Cache |",
        "|---|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            f"| `{row['path']}` | {row['median_ms']} | {row['min_ms']} | "
            f"{row['max_ms']} | {', '.join(row['cache'])} |"
        )
    OUTPUT_MD.write_text("\n".join(lines), encoding="utf-8")
    OUTPUT_JSON.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUTPUT_MD} and {OUTPUT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
