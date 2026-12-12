# Matriks Ketersediaan Indikator x Tahun

Dibuat: 2026-12-12T16:10:12.443197+00:00.
Sel = jumlah baris; `*` = kurang dari 27 x jumlah kategori. `—` = tidak ada baris pada tahun itu.

## Jendela chart

- C15 (K1+K4+K6 lengkap per wilayah): **2022, 2023, 2024**.
- C16 (FE1+FE3 lengkap per wilayah): **2013, 2014, 2015, 2016, 2017, 2018**.

## Matriks

| Dataset | Kategori | '05 | '06 | '07 | '08 | '09 | '10 | '11 | '12 | '13 | '14 | '15 | '16 | '17 | '18 | '19 | '20 | '21 | '22 | '23 | '24 | '25 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| stunting_pct | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | — |
| stunting_count | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| gizi_buruk_by_category | 3 | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 81 | 81 | 81 | 81 | 81 | 81 | — |
| underweight_bbu_count | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| ibu_hamil_count | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| persalinan_fasyankes_pct | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 |
| tablet_fe_by_type | 2 | 50* | 50* | 50* | 52* | 52* | 52* | 52* | 52* | 54 | 54 | 54 | 54 | 54 | 54 | 27* | 27* | 27* | 27* | 27* | — | — |
| anc_visit_pct | 3 | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 54* | 54* | 54* | 81 | 81 | 81 | 54* |
| komplikasi_ibu_hamil_est | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | — | — |
| asi_eksklusif_pct | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| bblr_pct | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| asi_eksklusif_count | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| bayi_lahir_count | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | — | — |
| imd_pct | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| diare_balita_count | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| sanitasi_layak_pct | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| puskesmas_count | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| posyandu_aktif_count | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| bidan_count | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| nakes_gizi_count | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| posyandu_count | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| balita_ditimbang_count | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 27 | 27 | 27 | 27 | 27 | 27 | 27 |

## Catatan

- Matriks memakai kategori global per dataset; tahun dengan kategori belum lengkap ditandai `*` meski semua wilayah ada.
- C15 hanya boleh memakai jendela K1/K4/K6 lengkap; C16 membandingkan FE1/FE3 hanya pada tahun keduanya tersedia penuh.
- Tahun di luar rentang dataset ditandai `—`; jangan mengisi dengan nol.