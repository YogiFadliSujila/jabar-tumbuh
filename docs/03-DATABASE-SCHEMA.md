# 03 — Skema Database (Supabase Postgres)

Sumber kebenaran: seluruh file di `supabase/migrations/` (urut `000N_*.sql`). Dokumen ini menjelaskan niat desain; bila kenyataan berubah, perbarui keduanya pada commit yang sama.

## Migrasi
| File | Isi |
|---|---|
| `0001_init.sql` | skema `meta`, `raw`, `core`, `mart`; tabel utama; RLS; view bersih |
| `0002_seed_catalog.sql` | seed 22 `meta.dataset` + 27 `core.region` (generated) |
| `0003_derived_views.sql` | view turunan (stunting hitung-ulang, per-1.000, cakupan Fe, kapasitas, ketersediaan, flag) |
| `0004_phase3b_catalog.sql` | grup tema (longgar), backfill `ceiling_100`, registri `meta.derived_indicator`, view gap sanitasi & kapasitas per 1.000 bayi lahir |

`0002` dihasilkan oleh `scripts/generate_seed_sql.py` dari `config/datasets.yaml` + `config/regions.yaml`; jangan edit manual. Generator memetakan grup tema baru ke grup lama untuk **membekukan** `0002`; grup tema diterapkan oleh `0004`. Verifikasi dengan `--check`.

**Rencana 0005 (belum diterapkan):** setelah UI tidak membaca grup lama, ganti `dataset_grp_check` agar hanya mengizinkan lima grup tema (`status_gizi`, `ibu_hamil_persalinan`, `bayi_asi`, `sanitasi_infeksi`, `layanan_pemantauan`).

Penerapan: `make migrate` atau `python scripts/apply_migrations.py` (membaca `DATABASE_URL`, mencatat file di `meta.schema_migration`). Alternatif: jalankan ketiga file lewat SQL editor Supabase secara berurutan.

## Skema
| Skema | Isi | Alasan |
|---|---|---|
| `meta` | `dataset` (katalog 22 indikator), `derived_indicator` (registri indikator turunan), `sync_run` (jejak sinkronisasi), `schema_migration` (migrasi diterapkan) | metadata & audit |
| `raw` | `snapshot` (jsonb + hash) | pemrosesan ulang tanpa memanggil Galura |
| `core` | `region`, `observation` (long), `v_observation_clean` | model analitik |
| `mart` | `insight`, `analytic_result`, view turunan | hasil pra-hitung & analitik |

## View turunan (`0003`)
- `mart.v_stunting_recompute` — resmi vs `stunting_count / balita_ditimbang × 100`; flags pembilang+penyebut.
- `mart.v_gizi_buruk_per_1000`, `mart.v_underweight_pct`, `mart.v_diare_per_1000` — normalisasi terhadap balita ditimbang.
- `mart.v_fe_coverage`, `mart.v_komplikasi_per_100` — normalisasi terhadap ibu hamil.
- `mart.v_posyandu_active_pct` — aktif/total.
- `mart.v_bblr_absolute` — `bblr_pct × bayi_lahir / 100`.
- `mart.v_capacity_ratios` — puskesmas/posyandu aktif/nakes per 10.000 balita; bidan per 1.000 ibu hamil.
- `mart.v_indicator_availability` - baris/wilayah/kategori per dataset-tahun.
- `mart.v_quality_flags` - baris ber-flag untuk halaman kualitas data.
- `mart.v_sanitasi_gap_pct` - `100 - sanitasi_layak_pct`; dipakai untuk indikator mendekati ceiling.
- `mart.v_capacity_per_1000_births` - puskesmas/nakes gizi per 1.000 `bayi_lahir_count`; hanya untuk perbandingan antarwilayah satu tahun (ADR-012).

## Keputusan desain
- **Long/tidy:** `observation(dataset_key, region_code, year, category, value, flags)`, unik pada empat kolom pertama. `category=''` bila tak ada dimensi kategori (agar constraint unik bekerja).
- **Nilai asli dipertahankan.** Koreksi/penyaringan dilakukan lewat `flags` + view, bukan menimpa `value`.
- **Flag** (array teks): `suspect_zero`, `negative`, `over_100_target_estimate`, `over_100_invalid`, `bad_denominator`, `denominator_volatility`, `ceiling_100`, `number_format_repaired`, `outlier`, `inconsistent`. `ceiling_100` dipasang untuk tahun yang dikonfigurasi di `config/datasets.yaml` (mis. sanitasi 2025) dan oleh detektor otomatis (≥90% baris 100, minimal 20 wilayah) dengan warning sinkronisasi; flag ini dianggap flag inti. Nilai tak terurai/missing tidak diberi flag - ingestion **gagal keras**. Aturan ada di `backend/app/ingestion/normalize.py`, ADR-009/010/011/012, dan `docs/02-DATA-CATALOG.md`.
- **Unit/tipe dari manifest**, bukan kolom `satuan` API. `unit` disimpan per observation.
- **RLS aktif tanpa policy publik.** Browser tidak pernah mengakses DB langsung; hanya backend (kredensial sisi-server).
- **Indeks:** `(dataset_key, year)` dan `(region_code, year)` untuk filter utama.

## Ingestion
- `fetch` live/offline → hash SHA-256 → `raw.snapshot`; hash sama = `skipped`.
- `normalize` ketat (wilayah/tahun/kategori/nilai) → flag.
- `load` upsert + hapus baris stale; `meta.sync_run` mencatat `running/success/skipped/failed`.
- CLI: `python -m app.ingestion.run --all --from-raw --dry-run` (lokal); Render tidak fetch (ADR-008).

## Koneksi
`DATABASE_URL` dari dasbor Supabase. Pilih mode koneksi (direct vs pooler) sesuai dukungan jaringan Render (cek IPv4/IPv6 & mode pooler di dokumentasi terkini). Atur ukuran pool kecil; backend bersifat baca-berat.
