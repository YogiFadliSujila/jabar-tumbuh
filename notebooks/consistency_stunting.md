# Uji Konsistensi Stunting

Dibuat: 2026-12-12T16:09:38.738228+00:00.
Rumus: `stunting_count / balita_ditimbang_count x 100` dibandingkan dengan `stunting_pct` pada wilayah+tahun yang sama.

## Ringkasan

- Pasangan total: **162**; dipakai: **160**; dikecualikan: **2**.
- Tahun irisan: 2019, 2020, 2021, 2022, 2023, 2024.
- Median persen resmi: **6.42%**; median hitung-ulang: **7.05%**.
- Selisih median: **-0.44 poin persen**; MAE **1.15 pp**; P90 |selisih| **3.05 pp**; maks |selisih| **10.58 pp**.
- Dalam ±1 pp: 110/160; ±2 pp: 137/160; ±5 pp: 154/160.
- Korelasi Pearson: **0.941**.
- Rasio median penyebut implisit/aktual: **1.094**.

## Per tahun

| Tahun | n | Median resmi | Median hitung-ulang | Selisih median | Dalam ±2 pp |
|---|---:|---:|---:|---:|---:|
| 2019 | 27 | 7.60% | 7.48% | -0.49 | 24/27 |
| 2020 | 27 | 10.23% | 11.56% | -1.94 | 13/27 |
| 2021 | 25 | 5.90% | 7.15% | -0.77 | 21/25 |
| 2022 | 27 | 4.78% | 5.73% | -0.37 | 26/27 |
| 2023 | 27 | 3.40% | 3.85% | -0.11 | 27/27 |
| 2024 | 27 | 3.58% | 4.56% | -0.42 | 26/27 |

## Penyebut tidak masuk akal

Ambang: < 1.000 balita ditimbang (nilai lain minimal 6.615).

- 3208 KABUPATEN KUNINGAN 2021: balita ditimbang=62.0, stunting=3665.0, pct resmi=5.37.
- 3209 KABUPATEN CIREBON 2021: balita ditimbang=142.0, stunting=15220.0, pct resmi=9.36.

## Wilayah-tahun menyimpang (|selisih| > 2 pp)

Ambang 2 pp dipilih untuk review; bukan batas statistik.

| Wilayah | Tahun | Resmi | Hitung ulang | Selisih |
|---|---:|---:|---:|---:|
| KOTA CIMAHI | 2020 | 11.52% | 22.10% | -10.58 |
| KABUPATEN BANDUNG BARAT | 2021 | 11.85% | 20.40% | -8.55 |
| KOTA DEPOK | 2020 | 8.09% | 16.44% | -8.35 |
| KOTA BANJAR | 2020 | 13.81% | 20.48% | -6.67 |
| KABUPATEN PANGANDARAN | 2019 | 21.67% | 28.06% | -6.39 |
| KABUPATEN SUMEDANG | 2020 | 11.91% | 16.92% | -5.01 |
| KABUPATEN PURWAKARTA | 2020 | 12.69% | 17.56% | -4.87 |
| KOTA BOGOR | 2020 | 7.65% | 12.40% | -4.75 |
| KABUPATEN CIAMIS | 2020 | 11.24% | 15.72% | -4.48 |
| KOTA CIMAHI | 2021 | 9.94% | 14.03% | -4.09 |
| KABUPATEN SUKABUMI | 2020 | 6.89% | 10.81% | -3.92 |
| KABUPATEN CIREBON | 2020 | 13.89% | 17.76% | -3.87 |
| KOTA DEPOK | 2021 | 3.51% | 7.15% | -3.64 |
| KABUPATEN TASIKMALAYA | 2020 | 18.97% | 22.46% | -3.49 |
| KABUPATEN BANDUNG | 2020 | 15.77% | 12.29% | +3.48 |
| KOTA BEKASI | 2019 | 10.69% | 7.24% | +3.45 |
| KABUPATEN KUNINGAN | 2020 | 7.98% | 10.99% | -3.01 |
| KOTA CIMAHI | 2019 | 9.06% | 12.04% | -2.98 |
| KABUPATEN BEKASI | 2020 | 4.27% | 7.20% | -2.93 |
| KOTA TASIKMALAYA | 2024 | 17.08% | 19.67% | -2.59 |
| KOTA TASIKMALAYA | 2022 | 12.65% | 15.19% | -2.54 |
| KABUPATEN MAJALENGKA | 2020 | 5.29% | 7.77% | -2.48 |
| KABUPATEN SUKABUMI | 2021 | 7.33% | 9.52% | -2.19 |

## Interpretasi

- Korelasi tinggi dan mayoritas pasangan dalam ±2 pp menunjukkan `balita_ditimbang_count` mendekati penyebut yang dipakai, tetapi bukan identik.
- Selisih cenderung negatif (hitung-ulang lebih tinggi), dengan variasi antartahun; 2020 paling menyimpang (selisih median -1.94 pp, 13/27 dalam ±2 pp). Jangan mengaitkan dengan pandemi tanpa bukti.
- Faktor definisi, cakupan penimbangan, dan pembulatan perlu dijelaskan di halaman Metodologi.
- Angka resmi `stunting_pct` tetap dipakai untuk chart outcome; hitung-ulang hanya alat uji kualitas, bukan pengganti.
- Dua penyebut 2021 (62 dan 142) tidak mungkin secara administratif; baris ini diberi flag kualitas dan dikecualikan dari statistik utama.