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
- `POST /api/v1/admin/sync?dataset=<key|all>` → **hanya development**; header `X-Admin-Token`. Di produksi/`SYNC_ENABLED=false` → 403; bila diaktifkan → 501 dengan instruksi menjalankan CLI. API **tidak pernah** fetch Galura (ADR-008).

**Metadata**
- `GET /api/v1/meta/datasets` → 22 indikator mentah (key, judul, kelompok tema, peran, unit, arah, ketersediaan tahun).
- `GET /api/v1/meta/derived` → registri indikator turunan (`source_view`, `value_column`, filter, deskripsi).
- `GET /api/v1/meta/regions` → 27 wilayah.
- `GET /api/v1/meta/years?indicator=` → tahun tersedia, termasuk indikator turunan.
- `GET /api/v1/meta/last-sync` → waktu & status sinkronisasi terakhir.

**Indikator (generik)**
- `GET /api/v1/observations?indicator=&year=&region=&category=&include_flagged=false&page=&per_page=` → baris tidy (batasi `per_page`).
- `GET /api/v1/observations?...` hanya untuk dataset mentah; indikator turunan memakai summary/trend/map.
- `GET /api/v1/indicators/{key}/summary?year=&category=` → min/median/max, rata-rata tak berbobot & berbobot (bila penyebut tersedia), n, `n_total`, `n_excluded`, flag. Statistik hanya memakai baris tanpa flag inti; `key` boleh dataset mentah atau indikator turunan.
- `GET /api/v1/indicators/{key}/trend?region=&category=&agg=median|weighted` → deret waktu (+ pita IQR bila `agg` dipilih); tiap titik memuat `n`, `n_total`, `n_excluded`, dan `flags` per tahun. Baris ber-flag inti dikeluarkan dari median/IQR; `meta.flags` menjumlahkan flag yang terlihat.
- `GET /api/v1/indicators/{key}/map?year=&category=` → nilai per kode wilayah untuk koroplet; `value=null` + `usable=false` untuk baris ber-flag inti, `raw_value` disertakan, `flags` per baris. Indikator turunan memakai `source_view` dari registri.

**Analitik** (dibuat sesuai chart *approved*; contoh)
- `GET /api/v1/analytics/inequality?indicator=` → per tahun: rentang, CV, Gini, rasio P90/P10.
- `GET /api/v1/analytics/convergence?indicator=&from=&to=` → level awal vs perubahan per wilayah + kemiringan & CI. *(belum diimplementasikan; chart C05 rejected)*
- `GET /api/v1/analytics/correlation?x=&y=&year=|pooled` → rho Spearman, CI bootstrap, n, titik per wilayah. *(belum diimplementasikan; chart C13 rejected)*
- `GET /api/v1/analytics/burden-vs-rate?year=` → persen & jumlah stunting per wilayah (bubble); baris tanpa flag inti, `flags` disertakan.
- `GET /api/v1/analytics/typology` → klaster wilayah + profil terstandardisasi. *(belum; C09 rejected)*
- `GET /api/v1/analytics/service-cascade?year=` → K1/K4/K6 + selisih; `flags` per baris dan `category_flags` per kategori; nilai ber-flag inti menjadi `null`.
- `GET /api/v1/analytics/fe-coverage?year=` → cakupan FE1/FE3 per wilayah (C16); `flags`, `usable`, `raw_coverage`.
- `GET /api/v1/analytics/yearly-change?from=&to=` → perubahan stunting per wilayah (C03); baris dengan flag inti di salah satu tahun dikeluarkan, `flags` disertakan.
- `GET /api/v1/analytics/capacity-ratio?year=` → rasio kapasitas per beban. *(belum; C19 rejected)*
- `GET /api/v1/analytics/consistency/stunting` → resmi vs hitung-ulang + selisih.
- `GET /api/v1/data-quality` → ringkasan flag per dataset (bukan di bawah `/analytics`).
- Flag inti: `suspect_zero`, `negative`, `bad_denominator`, `denominator_volatility`, `over_100_invalid`, `ceiling_100`. `over_100_target_estimate` tetap dipakai dengan label. Registri turunan: `meta.derived_indicator` (0004).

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

## Catatan implementasi Fase 4 (2026-12-12)
- Semua endpoint baca memakai amplop `data`+`meta`; `meta.data_version` = id sync sukses terakhir, `meta.cache.hit` diisi.
- Cache memori default (`CACHE_BACKEND=memory`), Redis opsional; kunci `v1:{path}?{query terurut}:{data_version}`, TTL `CACHE_TTL_SECONDS`; respons menyertakan `ETag`, `X-Cache`, `Cache-Control` (`HTTP_CACHE_MAX_AGE_SECONDS`, default 60 dtk). `data_version` sendiri di-cache 30 dtk (`DATA_VERSION_TTL_SECONDS`) agar cache hit tidak selalu menyentuh DB.
- Rate limit default 120/menit per IP (slowapi); CORS hanya origin di `CORS_ALLOW_ORIGINS`.
- Error seragam `{"error":{code,message,details}}` (404/422/429/500).
- Endpoint analitik hanya untuk chart approved; endpoint untuk chart rejected (convergence, correlation, typology, capacity) tidak dibuat. `mart.v_capacity_ratios` tetap tersedia untuk eksplorasi SQL.
- OpenAPI: `make openapi` → `backend/openapi.json`; tes kontrak memakai database tersinkron (`DATABASE_URL`/`TEST_DATABASE_URL`), skip di CI tanpa DB.
