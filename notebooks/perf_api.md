# Benchmark API lokal

Tiga permintaan per endpoint; cache memori proses API. Angka bukan patokan produksi.

| Endpoint | Median (ms) | Min (ms) | Max (ms) | X-Cache |
|---|---:|---:|---:|---|
| `/health` | 5.21 | 2.17 | 54.38 | n/a, n/a, n/a |
| `/api/v1/meta/datasets` | 96.06 | 96.0 | 1029.12 | MISS, HIT, HIT |
| `/api/v1/indicators/stunting_pct/summary?year=2024` | 274.69 | 272.5 | 303.79 | MISS, HIT, HIT |
| `/api/v1/analytics/yearly-change?from=2019&to=2024` | 94.47 | 90.61 | 105.93 | MISS, HIT, HIT |
| `/api/v1/insights?status=validated` | 92.33 | 91.55 | 94.98 | MISS, HIT, HIT |