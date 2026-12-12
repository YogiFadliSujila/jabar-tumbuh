# 01 — Arsitektur

## Diagram
```
Galura Jabar API ──▶ Sync job (lokal/CI, venv dev)
                     fetch → raw.snapshot → normalize → core.observation → mart.*
                                          │
                                          ▼
                              Supabase Postgres  ◀───────────┐
                              meta · raw · core · mart       │ miss
                                                              │
React SPA (Vercel) ──HTTPS──▶ FastAPI read API (Render) ─▶ Cache (memory | Redis)
                              /api/v1/*                       hit → kembalikan
```

## Prinsip
1. **Read path bebas Galura.** Pengguna → API kita → cache → DB. Galura hanya dipanggil oleh job sync di luar Render (lokal/CI); Render tidak pernah fetch (ADR-008).
2. **Idempoten.** Sinkronisasi dapat diulang tanpa efek samping (upsert pada kunci alami).
3. **Raw dulu.** Simpan salinan mentah (`raw.snapshot`, jsonb + hash) sebelum transformasi → bisa diproses ulang tanpa memanggil Galura.
4. **Satu model tidy.** `core.observation` (dataset, wilayah, tahun, kategori, nilai, flags).
5. **Pra-hitung yang berat, hitung-saat-diminta yang ringan.** Analitik (klaster, korelasi panel, konvergensi) → `mart.*` saat sync; agregasi sederhana → SQL + cache.
6. **Versi data = invalidasi cache.** Kunci cache memuat `data_version` (= id `meta.sync_run` sukses terakhir). Setelah sync, kunci baru otomatis dipakai.

## Alur sinkronisasi
1. Untuk tiap dataset di `meta.dataset`: ambil semua halaman (retry + timeout) → gabungkan.
2. Hitung `source_hash`; jika sama dengan snapshot terakhir → `status=skipped`.
3. Simpan `raw.snapshot` → normalisasi (string→numeric, kode wilayah, kategori) → pasang flag kualitas → upsert `core.observation`.
4. Jalankan job analitik (turunan, `mart.insight`, `mart.analytic_result`) bila ada perubahan data.
5. Catat `meta.sync_run`; naikkan `data_version`.
Pemicu: CLI lokal/CI (`make sync`) dengan `make setup-dev`. `POST /api/v1/admin/sync` hanya untuk environment development dan nonaktif secara default; Render produksi tidak boleh fetch Galura (ADR-008). Opsional GitHub Actions terjadwal menjalankan CLI sync dengan secret DB.

## Alur permintaan
Frontend → `GET /api/v1/...` → cek cache (`v1:{path}:{query terurut}:{data_version}`) → hit: kembalikan; miss: query DB → simpan ke cache (TTL `CACHE_TTL_SECONDS`) → kembalikan. Sertakan `ETag`/`Cache-Control` agar browser/CDN ikut menyimpan.

## Cache
- Antarmuka `CacheBackend.get/set/delete_prefix`. Implementasi: `MemoryCache` (cachetools TTL; default; tidak dibagi antarinstance) dan `RedisCache` (mis. Upstash; dibagi & bertahan).
- Gagal Redis ≠ gagal request: log peringatan lalu fallback ke DB.

## Ketahanan
| Risiko | Mitigasi |
|---|---|
| Galura mati / lambat | Tidak memengaruhi pengguna; sync gagal dicatat, snapshot lama tetap dilayani |
| Service gratis "tidur" (cold start) | Frontend: skeleton + pesan "API sedang bangun" + retry; `/health` ringan; cek batasan free tier terkini di dokumentasi penyedia |
| Proyek DB gratis dijeda saat tidak aktif | Catat di README cara membangunkan; pertimbangkan sync terjadwal sebagai "denyut" |
| Skema Galura berubah | Validasi skema saat ingest (kolom wajib); gagal keras + log jelas, jangan menulis data setengah benar |
| Lonjakan trafik | Cache agresif, rate limit, respons ber-ETag |

## Lingkungan
`development` (lokal; DB Supabase dev atau Postgres lokal) · `production` (Render + Supabase + Vercel). Konfigurasi hanya lewat env (`.env.example`).

## Pemetaan tanggung jawab modul backend
`api/` router tipis · `core/` config, logging, error · `db/` koneksi & query · `ingestion/` fetch/normalize/load/run · `analytics/` indikator turunan & uji statistik · `cache/` backend cache · `schemas/` model Pydantic respons.
