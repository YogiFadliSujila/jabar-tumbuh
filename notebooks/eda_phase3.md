# EDA Fase 3 — Stunting & Gizi Jabar

Dibuat: 2026-12-12T16:38:19.682756+00:00; sumber: database hasil sync 2026-12-12.
Stunting memakai `stunting_pct` resmi; baris ber-flag kualitas dikeluarkan kecuali dinyatakan lain. n wilayah = 27 (kecuali ditulis).

## Tren stunting (median, IQR, ketimpangan)

| Tahun | n | Median | Q1 | Q3 | CV | Gini | P90/P10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014 | 25 | 10.43% | 7.63% | 13.63% | 0.4342 | 0.2356 | 2.9094 |
| 2015 | 27 | 9.72% | 7.53% | 13.46% | 0.4344 | 0.2392 | 2.879 |
| 2016 | 27 | 9.94% | 6.94% | 13.42% | 0.4262 | 0.2266 | 2.6643 |
| 2017 | 27 | 9.39% | 6.17% | 12.885% | 0.4896 | 0.266 | 3.5229 |
| 2018 | 27 | 7.91% | 5.94% | 10.54% | 0.5447 | 0.2907 | 4.0082 |
| 2019 | 27 | 7.6% | 4.7% | 9.185% | 0.525 | 0.2675 | 3.0902 |
| 2020 | 27 | 10.23% | 6.645% | 13.13% | 0.4183 | 0.2331 | 2.7932 |
| 2021 | 27 | 5.9% | 4.505% | 9.475% | 0.5075 | 0.2774 | 3.5455 |
| 2022 | 27 | 4.78% | 3.09% | 8.21% | 0.6699 | 0.3606 | 6.7598 |
| 2023 | 27 | 3.4% | 2.14% | 7.845% | 0.6457 | 0.3513 | 5.5605 |
| 2024 | 27 | 3.58% | 2.405% | 8.085% | 0.7439 | 0.3851 | 5.6789 |

Berbobot balita ditimbang:

| Tahun | n | Rata-rata berbobot |
|---|---:|---:|
| 2019 | 27 | 6.9266% |
| 2020 | 27 | 10.0513% |
| 2021 | 25 | 6.9056% |
| 2022 | 25 | 5.7752% |
| 2023 | 27 | 4.3989% |
| 2024 | 27 | 5.2466% |

## Perubahan 2019 → 2024

n=27; median perubahan **-2.17 pp**; membaik 21, memburuk 6.

| Wilayah | 2019 | 2024 | Perubahan (pp) |
|---|---:|---:|---:|
| KABUPATEN PANGANDARAN | 21.67% | 1.95% | -19.72 |
| KABUPATEN INDRAMAYU | 15.39% | 2.49% | -12.90 |
| KOTA BEKASI | 10.69% | 2.89% | -7.80 |
| KOTA CIMAHI | 9.06% | 2.76% | -6.30 |
| KABUPATEN TASIKMALAYA | 15.06% | 9.2% | -5.86 |
| … | | | |
| KABUPATEN GARUT | 4.8% | 11.67% | +6.87 |
| KOTA TASIKMALAYA | 10.95% | 17.08% | +6.13 |
| KOTA BANDUNG | 6.53% | 8.85% | +2.32 |
| KOTA CIREBON | 11.21% | 13.04% | +1.83 |
| KABUPATEN BANDUNG | 7.32% | 8.87% | +1.55 |

## Konvergensi 2019 → 2024

n=27; Spearman level awal vs perubahan = **-0.3468** (p=0.07639); slope OLS -0.8034 pp/pp.

## Korelasi stunting dengan determinan (Spearman)

| Indikator | Tahun | n | rho | 95% CI bootstrap | p |
|---|---:|---:|---:|---|---:|
| sanitasi_layak_pct | 2024 | 27 | -0.1668 | [-0.5517, 0.2625] | 0.40575 |
| sanitasi_layak_pct | 2019 | 24 | 0.1816 | [-0.3034, 0.5667] | 0.395685 |
| asi_eksklusif_pct | 2024 | 27 | -0.1587 | [-0.5344, 0.2642] | 0.429066 |
| asi_eksklusif_pct | 2019 | 26 | 0.3149 | [-0.078, 0.7021] | 0.117178 |
| imd_pct | 2024 | 27 | -0.1184 | [-0.4929, 0.2562] | 0.556281 |
| imd_pct | 2019 | 27 | 0.1191 | [-0.2403, 0.4847] | 0.554173 |
| bblr_pct | 2024 | 26 | 0.425 | [0.0528, 0.6841] | 0.030459 |
| bblr_pct | 2019 | 27 | 0.5777 | [0.2503, 0.8241] | 0.001603 |
| persalinan_fasyankes_pct | 2024 | 22 | -0.0819 | [-0.4682, 0.3454] | 0.717112 |
| anc_k4_pct | 2024 | 20 | -0.1368 | [-0.5483, 0.3349] | 0.565096 |
| anc_k4_pct | 2019 | 21 | -0.2553 | [-0.6559, 0.2187] | 0.264068 |
| underweight_pct | 2024 | 23 | 0.8073 | [0.5423, 0.9085] | 3e-06 |
| underweight_pct | 2019 | 27 | 0.5183 | [0.107, 0.8354] | 0.005612 |
| diare_per_1000 | 2024 | 27 | 0.0812 | [-0.3776, 0.5034] | 0.687234 |
| diare_per_1000 | 2019 | 27 | -0.0641 | [-0.4804, 0.3625] | 0.750749 |
| posyandu_active_pct | 2024 | 27 | -0.1438 | [-0.4708, 0.2288] | 0.474405 |
| posyandu_active_pct | 2019 | 25 | 0.1431 | [-0.2502, 0.5278] | 0.49506 |
| puskesmas_per_10000 | 2024 | 27 | 0.2045 | [-0.1894, 0.5956] | 0.306172 |
| puskesmas_per_10000 | 2019 | 27 | 0.4988 | [0.153, 0.7261] | 0.008091 |
| nakes_gizi_per_10000 | 2024 | 27 | 0.0641 | [-0.3595, 0.4829] | 0.750749 |
| nakes_gizi_per_10000 | 2019 | 27 | 0.2271 | [-0.2384, 0.6277] | 0.254619 |
| posyandu_aktif_per_10000 | 2024 | 27 | 0.1471 | [-0.2746, 0.5342] | 0.463963 |
| posyandu_aktif_per_10000 | 2019 | 25 | 0.2392 | [-0.1639, 0.6131] | 0.24943 |

## Beban vs tingkat (2024)

| Wilayah | Stunting % | Jumlah stunting |
|---|---:|---:|
| KOTA TASIKMALAYA | 17.08% | 7190 |
| KOTA CIREBON | 13.04% | 2218 |
| KABUPATEN GARUT | 11.67% | 21806 |
| KABUPATEN TASIKMALAYA | 9.2% | 9686 |
| KABUPATEN SUKABUMI | 8.98% | 17463 |
| KABUPATEN BANDUNG | 8.87% | 21362 |
| KOTA BANDUNG | 8.85% | 8172 |
| KABUPATEN SUMEDANG | 7.32% | 5120 |
- Wilayah yang masuk top-5 tingkat **dan** top-5 beban: KABUPATEN GARUT, KABUPATEN SUKABUMI, KABUPATEN TASIKMALAYA.

## Layanan ibu hamil (2024)

n=19; median K1 85.51%, K4 85.36%, K6 82.3%; gap K1-K4 1.72 pp, K4-K6 3.36 pp.

| Wilayah | K1 | K4 | K1-K4 (pp) |
|---|---:|---:|---:|
| KOTA CIREBON | 78.53% | 73.31% | +5.22 |
| KABUPATEN PANGANDARAN | 78.58% | 73.77% | +4.81 |
| KOTA BANJAR | 76.47% | 72.63% | +3.84 |
| KOTA TASIKMALAYA | 88.17% | 84.85% | +3.32 |
| KABUPATEN SUBANG | 94.74% | 91.68% | +3.06 |
| KABUPATEN KARAWANG | 87.65% | 85.08% | +2.57 |
| KABUPATEN CIANJUR | 96.14% | 93.68% | +2.46 |
| KABUPATEN CIREBON | 98.61% | 96.21% | +2.40 |

## Tablet Fe (2018)

n=27; median FE1 100.6739%, FE3 94.9064%, gap 7.4786 pp.

## Guncangan 2019 → 2020

n=27; median perubahan stunting +2.54 pp; memburuk 19, membaik 8; median perubahan 2020→2021 -2.11 pp.

## Flag kualitas

| Flag | Baris |
|---|---:|
| bad_denominator | 2 |
| denominator_volatility | 7 |
| number_format_repaired | 4 |
| over_100_target_estimate | 173 |
| suspect_zero | 27 |