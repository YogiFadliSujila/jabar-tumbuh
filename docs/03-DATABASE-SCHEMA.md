# 03 — Skema Database (Supabase Postgres)

Sumber kebenaran: `supabase/migrations/0001_init.sql`. Dokumen ini menjelaskan niat desain; bila kenyataan berubah, perbarui keduanya pada commit yang sama.

## Skema
| Skema | Isi | Alasan |
|---|---|---|
| `meta` | `dataset` (katalog 22 indikator), `sync_run` (jejak sinkronisasi) | metadata & audit |
| `raw` | `snapshot` (jsonb + hash) | pemrosesan ulang tanpa memanggil Galura |
| `core` | `region`, `observation` (long), `v_observation_clean` | model analitik |
| `mart` | `insight`, `analytic_result` | hasil pra-hitung |

## Keputusan desain
- **Long/tidy:** `observation(dataset_key, region_code, year, category, value, flags)`, unik pada empat kolom pertama. `category=''` bila tak ada dimensi kategori (agar constraint unik bekerja).
- **Nilai asli dipertahankan.** Koreksi/penyaringan dilakukan lewat `flags` + view, bukan menimpa `value`.
- **Flag** (array teks): `suspect_zero`, `over_100`, `outlier`, `missing`, `inconsistent`. Aturan penetapan flag didokumentasikan di `backend/app/ingestion/normalize.py` dan `docs/02-DATA-CATALOG.md`.
- **RLS aktif tanpa policy publik.** Browser tidak pernah mengakses DB langsung; hanya backend (kredensial sisi-server).
- **Indeks:** `(dataset_key, year)` dan `(region_code, year)` untuk filter utama.

## Migrasi berikutnya (disarankan)
- `0002_seed_meta.sql` — isi `meta.dataset` dari `config/datasets.yaml` (dihasilkan skrip, bukan ditulis tangan).
- `0003_seed_region.sql` — 27 wilayah dari `metadata_filter` (pastikan nama & tipe).
- `0004_views_derived.sql` — view indikator turunan (rasio, per-1.000) sesuai `02-DATA-CATALOG.md`.
- Tiap migrasi: idempoten bila memungkinkan (`if not exists`), kecil, diberi komentar tujuan.

## Aturan perubahan skema
1. Tulis migrasi baru; jangan mengedit migrasi yang sudah diterapkan di produksi.
2. Uji di DB dev dulu; sertakan tes yang menyentuh perubahan.
3. Jangan `DROP` data tanpa persetujuan manusia.

## Koneksi
`DATABASE_URL` dari dasbor Supabase. Pilih mode koneksi (direct vs pooler) sesuai dukungan jaringan Render (cek IPv4/IPv6 & mode pooler di dokumentasi terkini). Atur ukuran pool kecil; backend bersifat baca-berat.
