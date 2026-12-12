# TASKS — Backlog Terurut
Centang `[x]` saat selesai & terverifikasi. Tambah tugas baru di fase terkait; jangan menghapus riwayat.

## Fase 0 — Bootstrap
- [x] T0.1 `git init`, commit awal template, pastikan `.env` di-ignore
- [x] T0.2 Buat venv backend; `pip-compile`/freeze `requirements.in` → `requirements.txt`
- [x] T0.3 `backend/app/main.py` minimal + endpoint `/health` + tes
- [x] T0.4 Konfigurasi `ruff`, `pytest`; `make lint` & `make test` berjalan
- [x] T0.5 CI sederhana di `.github/workflows/ci.yml` (lint + test)

## Fase 1 — Penemuan & Profil Data
- [x] T1.1 Klien HTTP Galura (httpx, timeout, retry) + temukan parameter paginasi
- [x] T1.2 Unduh 22 dataset penuh ke `data/raw/<key>.json`
- [x] T1.3 `scripts/profile_datasets.py`: baris, wilayah, tahun, tipe nilai, nol, >100, duplikat, outlier
- [x] T1.4 Verifikasi 20 dataset yang belum `schema_verified`; perbarui `config/datasets.yaml`
- [x] T1.5 Tulis hasil profil ke `docs/02-DATA-CATALOG.md` §Hasil profil + daftar masalah kualitas
- [x] T1.6 Cek konsistensi: `stunting_pct` vs `stunting_count / balita_ditimbang_count`
- [x] T1.7 Catat lisensi/syarat penggunaan tiap dataset
- [x] T1.8 Simpan fixture kecil per dataset
- [ ] **STOP & REVIEW 1** — disetujui 2026-12-12 dengan 8 syarat (lihat T1.9–T1.14)

### Tindak lanjut STOP & REVIEW 1 (disetujui 2026-12-12)
- [x] T1.9 Klien Galura pluggable; `curl_cffi` hanya dev; Render tidak fetch
- [x] T1.10 Pisahkan `over_100_target_estimate` vs `over_100_invalid` + sebaran per dataset
- [x] T1.11 Audit & aturan `bad_denominator` (balita ditimbang, ibu hamil, bayi lahir) + propagasi
- [x] T1.12 Lengkapi konsistensi stunting: MAE, P90, max |selisih|, daftar wilayah-tahun menyimpang
- [x] T1.13 Matriks ketersediaan indikator × tahun; perbarui status C15/C16
- [x] T1.14 Tahan fitur unduh CSV sampai ketentuan penggunaan diperiksa manusia

## Fase 2 — Database & Ingestion
- [x] T2.1 Buat proyek Supabase (manusia) & isi `DATABASE_URL`; jalankan `0001_init.sql`
- [x] T2.2 Migrasi seed `meta.dataset` (dari `config/datasets.yaml`) dan `core.region`
- [x] T2.3 Modul `ingestion/fetch.py` (semua halaman, hash sumber)
- [x] T2.4 `ingestion/normalize.py` (string→numeric, kategori, kode wilayah) + flag kualitas
  - Wajib: desimal koma/dot berbasis `value_type`; kasus ambigu diuji; nilai tak terurai = gagal keras.
  - Unit/tipe dari `config/datasets.yaml`, bukan kolom `satuan` API (tes persalinan = persen).
  - Flag `over_100_target_estimate`/`over_100_invalid` + `bad_denominator`/`denominator_volatility`; propagasi ke indikator turunan.
- [x] T2.5 `ingestion/load.py` upsert idempoten + `meta.sync_run` — terverifikasi terhadap Postgres
- [x] T2.6 CLI `python -m app.ingestion.run --all | --dataset <key>`
- [x] T2.7 Tes: normalisasi, flag, idempotensi, penolakan baris rusak — unit selesai; integrasi Postgres skipped sampai DB
- [x] T2.8 View/tabel turunan (rasio, per-1.000, dsb.) sesuai Playbook — terverifikasi di Postgres
- [x] T2.9 Dokumentasikan `docs/03-DATABASE-SCHEMA.md` agar sesuai kenyataan

## Fase 3 — Analitik & Insight
- [x] T3.1 Notebook EDA per kelompok (outcome, determinan, layanan, kapasitas) — `eda_phase3` + `eda_robustness`
- [x] T3.2 Hitung indikator turunan & simpan sebagai view/mart
- [x] T3.3 Uji tiap hipotesis di Chart Catalog (statistik + uji ketahanan tanpa data ber-flag)
- [x] T3.4 Isi `INSIGHT_LOG.md` (bukti lengkap) — target ≥ 10 validated
- [x] T3.5 Perbarui status tiap chart (approved/rejected + alasan)
- [x] T3.6 Modul `analytics/` yang dapat dijalankan ulang + simpan ke `mart.insight`
- [ ] **STOP & REVIEW 2** — menunggu persetujuan manusia atas insight & daftar chart final

## Fase 4 — API
- [x] T4.1 Lapisan cache (`memory`, `redis`) + kunci ber-`data_version`
- [x] T4.2 Endpoint meta (`datasets`, `indicators`, `regions`, `years`)
- [x] T4.3 Endpoint indikator (`summary`, `trend`, `map`, `observations`)
- [x] T4.4 Endpoint analitik sesuai chart *approved*
- [x] T4.5 `insights`, `data-quality`, `admin/sync` (token); admin/sync nonaktif di produksi (`SYNC_ENABLED=false`, ADR-008)
- [x] T4.6 CORS allowlist, rate limit, penanganan error seragam
- [x] T4.7 Tes kontrak + ekspor `openapi.json`

## Fase 5 — Frontend
- [x] T5.1 Scaffold Vite + React + TS (CLI resmi); Tailwind; oxlint (template Vite 9)
- [x] T5.2 Klien API bertipe (dari OpenAPI) + TanStack Query
- [x] T5.3 Layout, navigasi, filter tahun di URL (Explorer) — filter global penuh menyusul
- [x] T5.4 Komponen `InsightChart` (judul=temuan, subjudul, sumber, catatan, flag)
- [ ] T5.5 GeoJSON batas kab/kota Jabar (verifikasi lisensi, sederhanakan) + peta koroplet — **ditunda**
- [ ] T5.6 Halaman: Ringkasan · Peta & Tren · Ketimpangan · Determinan · Layanan Ibu & Bayi · Kapasitas · Kualitas Data & Metodologi · Data Explorer — **6 halaman inti selesai**
- [ ] T5.7 State loading/error/kosong; tabel data alternatif per chart — loading/error + tabel ada; empty state belum menyeluruh
- [ ] T5.8 Responsif, aksesibilitas, palet ramah buta warna — dasar; audit penuh belum
- [ ] T5.9 Unduh CSV — **TAHAN** sampai ketentuan penggunaan Galura diperiksa manusia (syarat review 8)
- [ ] **STOP & REVIEW 3**

## Fase 6 — Integrasi & QA
- [ ] T6.1 Tes e2e alur utama (Playwright) + screenshot QA
- [ ] T6.2 Audit performa (ukuran bundel, waktu respons API, cache hit rate)
- [ ] T6.3 Audit aksesibilitas & keamanan (checklist `09-QUALITY-AND-TESTING.md`)

## Fase 7 — Deploy
- [ ] T7.1 Deploy API ke Render (blueprint) + health check
- [ ] T7.2 Deploy frontend ke Vercel + `VITE_API_BASE_URL`
- [ ] T7.3 Atur CORS produksi; smoke test; sync produksi pertama
- [ ] T7.4 (Opsional) jadwal sync berkala via GitHub Actions
- [ ] T7.5 Finalisasi README, halaman Metodologi, catatan lisensi & sumber
- [ ] **STOP & REVIEW 4**
