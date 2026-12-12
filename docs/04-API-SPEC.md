# 04 — Spesifikasi API (FastAPI, `/api/v1`)

Hanya GET kecuali sinkronisasi admin. Semua respons JSON. Dokumentasi otomatis di `/docs`; ekspor `openapi.json` ke `backend/openapi.json` untuk membangkitkan tipe frontend.

## Amplop respons
```json
{
  "data": [...],
  "meta": {
    "indicator": "stunting_pct",
    "unit": "persen",
    "year": 2024,
    "n": 27,
    "flags": {"suspect_zero": 0, "over_100": 0, "outlier": 2},
    "source": "Galura Jabar",
    "data_version": 12,
    "computed_at": "2026-12-12T00:00:00Z",
    "cache": {"hit": true}
  }
}
```
Error seragam: `{"error": {"code": "invalid_param", "message": "...", "details": {...}}}` dengan status HTTP yang sesuai. Validasi parameter lewat Pydantic; tolak indikator/tahun tak dikenal dengan 422.

## Endpoint
**Operasional**
- `GET /health` → `{status:"ok"}` (ringan, tanpa DB).
- `POST /api/v1/admin/sync?dataset=<key|all>` → **hanya development**; header `X-Admin-Token`; nonaktif di produksi (`SYNC_ENABLED=false`). Menjalankan sinkronisasi; membalas `sync_run` id. Produksi: sync dijalankan di lokal/CI (ADR-008).

**Metadata**
- `GET /api/v1/meta/datasets` → 22 indikator (key, judul, kelompok, peran, unit, arah, ketersediaan tahun).
- `GET /api/v1/meta/regions` → 27 wilayah.
- `GET /api/v1/meta/years?indicator=` → tahun tersedia.
- `GET /api/v1/meta/last-sync` → waktu & status sinkronisasi terakhir.

**Indikator (generik)**
- `GET /api/v1/observations?indicator=&year=&region=&category=&include_flagged=false&page=&per_page=` → baris tidy (batasi `per_page`).
- `GET /api/v1/indicators/{key}/summary?year=` → min/median/max, rata-rata tak berbobot & berbobot (bila penyebut tersedia), n, flag.
- `GET /api/v1/indicators/{key}/trend?region=&agg=median|weighted` → deret waktu (+ pita IQR bila `agg` dipilih).
- `GET /api/v1/indicators/{key}/map?year=` → nilai per kode wilayah untuk koroplet (+ flag).

**Analitik** (dibuat sesuai chart *approved*; contoh)
- `GET /api/v1/analytics/inequality?indicator=` → per tahun: rentang, CV, Gini, rasio P90/P10.
- `GET /api/v1/analytics/convergence?indicator=&from=&to=` → level awal vs perubahan per wilayah + kemiringan & CI.
- `GET /api/v1/analytics/correlation?x=&y=&year=|pooled` → rho Spearman, CI bootstrap, n, titik per wilayah.
- `GET /api/v1/analytics/burden-vs-rate?year=` → persen & jumlah stunting per wilayah (bubble).
- `GET /api/v1/analytics/typology` → klaster wilayah + profil terstandardisasi.
- `GET /api/v1/analytics/service-cascade?year=` → K1/K4/K6 + selisih.
- `GET /api/v1/analytics/capacity-ratio?year=` → rasio kapasitas per beban.
- `GET /api/v1/analytics/consistency/stunting` → resmi vs hitung-ulang + selisih.

**Insight & kualitas**
- `GET /api/v1/insights?status=validated` · `GET /api/v1/insights/{id}`
- `GET /api/v1/data-quality` → ringkasan flag per dataset/tahun/wilayah (untuk halaman Metodologi).

## Aturan implementasi
- Router tipis; logika di `analytics/` dan `db/`. Setiap endpoint punya skema respons Pydantic.
- Parameter `include_flagged` default `false` untuk analitik; endpoint data mentah boleh `true`.
- Cache: dekorator/utility yang membentuk kunci `v1:{path}:{query terurut}:{data_version}`; TTL dari env. Tambahkan `ETag` dan `Cache-Control: public, max-age=…`.
- CORS: hanya origin di `CORS_ALLOW_ORIGINS`. Rate limit per IP (slowapi). `admin/sync` hanya dengan token & dibatasi lebih ketat.
- Jangan pernah mengembalikan kredensial/DSN dalam error. Log struktural (JSON) dengan id permintaan.
- Waktu respons target: P95 < 500 ms untuk cache hit di produksi (di luar cold start).
- Tes kontrak: tiap endpoint punya tes status, bentuk respons, dan kasus parameter salah.
