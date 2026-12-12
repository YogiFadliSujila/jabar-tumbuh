# Profil Dataset Galura Jabar

Dibuat: 2026-12-12T16:08:17.610114+00:00. Sumber: snapshots `data/raw/` (tidak di-commit).
Metode: nilai dikonversi ke angka; outlier = di luar 1,5 x IQR per grup tahun+kategori; grid = 27 wilayah x tahun x kategori.

## Ringkasan

| Dataset | Baris | Wilayah | Tahun | Kategori | Field nilai | Nol | >100 (T/I) | Duplikat | Outlier | Satuan |
|---|---:|---:|---|---|---|---:|---:|---:|---:|---|
| stunting_pct | 297 | 27/27 | 2014-2024 (11) | — | persentase_balita_stunting | 2 | 0 (0/0) | 0 | 8 | PERSEN |
| stunting_count | 324 | 27/27 | 2014-2025 (12) | — | jumlah_balita_stunting | 2 | - | 0 | 19 | ORANG |
| gizi_buruk_by_category | 486 | 27/27 | 2019-2024 (6) | kategori_gizi_buruk | jumlah_balita | 0 | - | 0 | 36 | ORANG |
| underweight_bbu_count | 189 | 27/27 | 2019-2025 (7) | — | jumlah_balita | 0 | - | 0 | 13 | ORANG |
| ibu_hamil_count | 270 | 27/27 | 2016-2025 (10) | — | jumlah_ibu_hamil | 0 | - | 0 | 11 | ORANG |
| persalinan_fasyankes_pct | 135 | 27/27 | 2021-2025 (5) | — | persentase_ibu_bersalin_di_fasyankes | 0 | 27 (27/0) | 0 | 6 | ORANG |
| tablet_fe_by_type | 869 | 27/27 | 2005-2023 (19) | jenis_tablet | jumlah_bumil | 1 | - | 0 | 32 | ORANG |
| anc_visit_pct | 459 | 27/27 | 2019-2025 (7) | jenis_kunjungan | persentase_kunjungan | 0 | 139 (139/0) | 0 | 26 | PERSEN |
| komplikasi_ibu_hamil_est | 135 | 27/27 | 2019-2023 (5) | — | jumlah_perkiraan_bumil | 0 | - | 0 | 6 | ORANG |
| asi_eksklusif_pct | 216 | 27/27 | 2018-2025 (8) | — | persentase_pemberian_asi | 1 | 4 (4/0) | 0 | 11 | PERSEN |
| bblr_pct | 189 | 27/27 | 2019-2025 (7) | — | persentase_bblr | 8 | 0 (0/0) | 0 | 1 | PERSEN |
| asi_eksklusif_count | 189 | 27/27 | 2019-2025 (7) | — | jumlah_bayi | 0 | - | 0 | 8 | ORANG |
| bayi_lahir_count | 135 | 27/27 | 2019-2023 (5) | — | jumlah_bayi | 0 | - | 0 | 6 | ORANG |
| imd_pct | 189 | 27/27 | 2019-2025 (7) | — | persentase_imd | 0 | 1 (1/0) | 0 | 10 | PERSEN |
| diare_balita_count | 189 | 27/27 | 2019-2025 (7) | — | jumlah_kasus | 0 | - | 0 | 14 | ORANG |
| sanitasi_layak_pct | 324 | 27/27 | 2014-2025 (12) | — | persentase_sanitasi_layak | 2 | 2 (2/0) | 0 | 15 | PERSEN |
| puskesmas_count | 270 | 27/27 | 2016-2025 (10) | — | jumlah_puskesmas | 0 | - | 0 | 10 | UNIT |
| posyandu_aktif_count | 189 | 27/27 | 2019-2025 (7) | — | jumlah_posyandu_aktif | 7 | - | 0 | 8 | UNIT |
| bidan_count | 270 | 27/27 | 2016-2025 (10) | — | jumlah_bidan | 0 | - | 0 | 4 | ORANG |
| nakes_gizi_count | 270 | 27/27 | 2016-2025 (10) | — | jumlah_nakes_gizi | 4 | - | 0 | 13 | ORANG |
| posyandu_count | 270 | 27/27 | 2016-2025 (10) | — | jumlah_posyandu | 0 | - | 0 | 10 | UNIT |
| balita_ditimbang_count | 189 | 27/27 | 2019-2025 (7) | — | jumlah_balita | 0 | - | 0 | 8 | ORANG |

## Sebaran nilai >100%

| Dataset | Total | 100-110 | 110-125 | 125-150 | 150-200 | >200 | Target estimate | Invalid |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| persalinan_fasyankes_pct | 27 | 21 | 4 | 2 | 0 | 0 | 27 | 0 |
| anc_visit_pct | 139 | 107 | 16 | 14 | 2 | 0 | 139 | 0 |
| asi_eksklusif_pct | 4 | 1 | 1 | 1 | 1 | 0 | 4 | 0 |
| imd_pct | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 |
| sanitasi_layak_pct | 2 | 0 | 0 | 0 | 2 | 0 | 2 | 0 |

## Temuan per dataset

### stunting_pct

- Nilai: `persentase_balita_stunting` (percent); rentang 0-23,80; median 7,83; n=297.
- Wilayah: 27/27; tahun: 2014-2024 (11); kategori: 0; cakupan grid 100.0%.
- Masalah: 2 nilai nol; 8 outlier IQR dalam grup tahun/kategori
- Contoh nol: KABUPATEN SUMEDANG 2014, KABUPATEN INDRAMAYU 2014.
- Contoh outlier: KABUPATEN TASIKMALAYA 2014 = 23.8 (batas [-1.815, 22.545]).

### stunting_count

- Nilai: `jumlah_balita_stunting` (count); rentang 0-46.412; median 6.073; n=324.
- Wilayah: 27/27; tahun: 2014-2025 (12); kategori: 0; cakupan grid 100.0%.
- Masalah: 2 nilai nol; 19 outlier IQR dalam grup tahun/kategori
- Contoh nol: KABUPATEN SUMEDANG 2014, KABUPATEN INDRAMAYU 2014.
- Contoh outlier: KABUPATEN BANDUNG 2018 = 21131.0 (batas [-6055.5, 20480.5]).

### gizi_buruk_by_category

- Nilai: `jumlah_balita` (count); rentang 39-86.706; median 3.986,50; n=486.
- Wilayah: 27/27; tahun: 2019-2024 (6); kategori: 3; cakupan grid 100.0%.
- Masalah: 36 outlier IQR dalam grup tahun/kategori
- Kategori per tahun: 2019: BALITA GIZI KURANG, BALITA KURUS, BALITA PENDEK; 2020: BALITA GIZI KURANG, BALITA KURUS, BALITA PENDEK; 2021: BALITA GIZI KURANG, BALITA KURUS, BALITA PENDEK; 2022: BALITA GIZI KURANG, BALITA KURUS, BALITA PENDEK; 2023: BALITA GIZI KURANG, BALITA KURUS, BALITA PENDEK; 2024: BALITA GIZI KURANG, BALITA KURUS, BALITA PENDEK.
- Contoh outlier: KABUPATEN BOGOR 2019 = 20999.0 (batas [-4031.25, 15198.75]).

### underweight_bbu_count

- Nilai: `jumlah_balita` (count); rentang 5,84-21.322; median 5.022; n=189.
- Wilayah: 27/27; tahun: 2019-2025 (7); kategori: 0; cakupan grid 100.0%.
- Masalah: 13 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2019 = 20999.0 (batas [-4031.25, 15198.75]).

### ibu_hamil_count

- Nilai: `jumlah_ibu_hamil` (count); rentang 2.951-128.743; median 29.601,50; n=270.
- Wilayah: 27/27; tahun: 2016-2025 (10); kategori: 0; cakupan grid 100.0%.
- Masalah: 11 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2016 = 126474.0 (batas [-23098.0, 92006.0]).

### persalinan_fasyankes_pct

- Nilai: `persentase_ibu_bersalin_di_fasyankes` (percent); rentang 58,24-142,70; median 96,10; n=135.
- Wilayah: 27/27; tahun: 2021-2025 (5); kategori: 0; cakupan grid 100.0%.
- Masalah: 27 nilai >100% (target_estimate=27, invalid=0); 6 outlier IQR dalam grup tahun/kategori; satuan tidak konsisten dengan value_type: ['ORANG']
- Contoh >100%: KABUPATEN CIAMIS 2021=110.7, KABUPATEN KUNINGAN 2021=108.3, KABUPATEN CIREBON 2021=131.1, KABUPATEN MAJALENGKA 2021=106.8, KABUPATEN SUMEDANG 2021=104.4.
- Contoh outlier: KABUPATEN CIREBON 2021 = 131.1 (batas [81.175, 119.375]).

### tablet_fe_by_type

- Nilai: `jumlah_bumil` (count); rentang 0-126.503; median 32.089; n=869.
- Wilayah: 27/27; tahun: 2005-2023 (19); kategori: 2; cakupan grid 84.7%.
- Masalah: 1 nilai nol; 32 outlier IQR dalam grup tahun/kategori; grid tidak penuh: 869/1026 baris; 16 grup tahun/kategori dengan <27 wilayah
- Contoh nol: KABUPATEN CIANJUR 2005.
- Kategori per tahun: 2005: FE1, FE3; 2006: FE1, FE3; 2007: FE1, FE3; 2008: FE1, FE3; 2009: FE1, FE3; 2010: FE1, FE3; 2011: FE1, FE3; 2012: FE1, FE3; 2013: FE1, FE3; 2014: FE1, FE3; 2015: FE1, FE3; 2016: FE1, FE3; 2017: FE1, FE3; 2018: FE1, FE3; 2019: FE3; 2020: FE3; 2021: FE3; 2022: FE3; 2023: FE3.
- Grup tidak lengkap: 2005 {'jenis_tablet': 'FE1'} = 25 wilayah; 2005 {'jenis_tablet': 'FE3'} = 25 wilayah; 2006 {'jenis_tablet': 'FE1'} = 25 wilayah.
- Contoh outlier: KABUPATEN BOGOR 2005 = 96980.0 (batas [-18204.0, 72956.0]).

### anc_visit_pct

- Nilai: `persentase_kunjungan` (percent); rentang 59,80-189,90; median 96,70; n=459.
- Wilayah: 27/27; tahun: 2019-2025 (7); kategori: 3; cakupan grid 81.0%.
- Masalah: 139 nilai >100% (target_estimate=139, invalid=0); 26 outlier IQR dalam grup tahun/kategori; grid tidak penuh: 459/567 baris
- Contoh >100%: KABUPATEN BOGOR 2019=101.0, KABUPATEN SUKABUMI 2019=107.2, KABUPATEN CIANJUR 2019=107.8, KABUPATEN GARUT 2019=106.9, KABUPATEN TASIKMALAYA 2019=105.3.
- Kategori per tahun: 2019: K1, K4; 2020: K1, K4; 2021: K1, K4; 2022: K1, K4, K6; 2023: K1, K4, K6; 2024: K1, K4, K6; 2025: K1, K6.
- Contoh outlier: KABUPATEN CIREBON 2019 = 132.6 (batas [90.75, 117.55]).

### komplikasi_ibu_hamil_est

- Nilai: `jumlah_perkiraan_bumil` (count); rentang 590-25.749; median 5.889; n=135.
- Wilayah: 27/27; tahun: 2019-2023 (5); kategori: 0; cakupan grid 100.0%.
- Masalah: 6 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2019 = 25659.0 (batas [-4493.5, 17658.5]).

### asi_eksklusif_pct

- Nilai: `persentase_pemberian_asi` (percent); rentang 0-172,32; median 72,70; n=216.
- Wilayah: 27/27; tahun: 2018-2025 (8); kategori: 0; cakupan grid 100.0%.
- Masalah: 1 nilai nol; 4 nilai >100% (target_estimate=4, invalid=0); 11 outlier IQR dalam grup tahun/kategori
- Contoh nol: KABUPATEN KUNINGAN 2018.
- Contoh >100%: KABUPATEN TASIKMALAYA 2018=114.95, KOTA CIREBON 2019=109.66, KABUPATEN MAJALENGKA 2020=172.32, KABUPATEN SUBANG 2023=133.6.
- Contoh outlier: KABUPATEN TASIKMALAYA 2018 = 114.95 (batas [-14.555, 102.605]).

### bblr_pct

- Nilai: `persentase_bblr` (percent); rentang 0-21; median 3,10; n=189.
- Wilayah: 27/27; tahun: 2019-2025 (7); kategori: 0; cakupan grid 100.0%.
- Masalah: 8 nilai nol; 1 outlier IQR dalam grup tahun/kategori
- Contoh nol: KABUPATEN CIANJUR 2023, KABUPATEN TASIKMALAYA 2023, KABUPATEN CIAMIS 2023, KABUPATEN SUBANG 2023, KABUPATEN BANDUNG BARAT 2023.
- Contoh outlier: KOTA BANJAR 2021 = 21.0 (batas [-1.225, 6.975]).

### asi_eksklusif_count

- Nilai: `jumlah_bayi` (count); rentang 714-257.952; median 9.488; n=189.
- Wilayah: 27/27; tahun: 2019-2025 (7); kategori: 0; cakupan grid 100.0%.
- Masalah: 8 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2021 = 59040.0 (batas [-13142.25, 34171.75]).

### bayi_lahir_count

- Nilai: `jumlah_bayi` (count); rentang 2.727-139.565; median 26.472; n=135.
- Wilayah: 27/27; tahun: 2019-2023 (5); kategori: 0; cakupan grid 100.0%.
- Masalah: 6 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2019 = 116630.0 (batas [-18588.5, 80399.5]).

### imd_pct

- Nilai: `persentase_imd` (percent); rentang 15,02-113,22; median 87,27; n=189.
- Wilayah: 27/27; tahun: 2019-2025 (7); kategori: 0; cakupan grid 100.0%.
- Masalah: 1 nilai >100% (target_estimate=1, invalid=0); 10 outlier IQR dalam grup tahun/kategori
- Contoh >100%: KABUPATEN CIAMIS 2020=113.22.
- Contoh outlier: KABUPATEN TASIKMALAYA 2019 = 44.53 (batas [62.135, 109.135]).

### diare_balita_count

- Nilai: `jumlah_kasus` (count); rentang 651-48.589; median 6.549; n=189.
- Wilayah: 27/27; tahun: 2019-2025 (7); kategori: 0; cakupan grid 100.0%.
- Masalah: 14 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2019 = 48589.0 (batas [-12448.75, 41189.25]).

### sanitasi_layak_pct

- Nilai: `persentase_sanitasi_layak` (percent); rentang 0-173; median 80,95; n=324.
- Wilayah: 27/27; tahun: 2014-2025 (12); kategori: 0; cakupan grid 100.0%.
- Masalah: 2 nilai nol; 2 nilai >100% (target_estimate=2, invalid=0); 15 outlier IQR dalam grup tahun/kategori
- Contoh nol: KOTA TASIKMALAYA 2018, KABUPATEN GARUT 2019.
- Contoh >100%: KOTA SUKABUMI 2019=152.0, KOTA DEPOK 2019=173.0.
- Contoh outlier: KABUPATEN BOGOR 2014 = 6.85 (batas [9.7575, 110.6975]).

### puskesmas_count

- Nilai: `jumlah_puskesmas` (count); rentang 10-101; median 37; n=270.
- Wilayah: 27/27; tahun: 2016-2025 (10); kategori: 0; cakupan grid 100.0%.
- Masalah: 10 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2016 = 101.0 (batas [-16.75, 89.25]).

### posyandu_aktif_count

- Nilai: `jumlah_posyandu_aktif` (count); rentang 0-5.022; median 1.346; n=189.
- Wilayah: 27/27; tahun: 2019-2025 (7); kategori: 0; cakupan grid 100.0%.
- Masalah: 7 nilai nol; 8 outlier IQR dalam grup tahun/kategori
- Contoh nol: KABUPATEN SUKABUMI 2019, KOTA CIREBON 2019, KABUPATEN GARUT 2025, KABUPATEN MAJALENGKA 2025, KOTA BOGOR 2025.
- Contoh outlier: KABUPATEN BANDUNG 2019 = 4234.0 (batas [-1155.75, 2898.25]).

### bidan_count

- Nilai: `jumlah_bidan` (count); rentang 57-3.061; median 834; n=270.
- Wilayah: 27/27; tahun: 2016-2025 (10); kategori: 0; cakupan grid 100.0%.
- Masalah: 4 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2017 = 1696.0 (batas [-282.0, 1378.0]).

### nakes_gizi_count

- Nilai: `jumlah_nakes_gizi` (count); rentang 0-333; median 67; n=270.
- Wilayah: 27/27; tahun: 2016-2025 (10); kategori: 0; cakupan grid 100.0%.
- Masalah: 4 nilai nol; 13 outlier IQR dalam grup tahun/kategori
- Contoh nol: KABUPATEN PANGANDARAN 2018, KOTA BANDUNG 2018, KOTA TASIKMALAYA 2018, KABUPATEN TASIKMALAYA 2021.
- Contoh outlier: KABUPATEN BOGOR 2017 = 150.0 (batas [-16.75, 109.25]).

### posyandu_count

- Nilai: `jumlah_posyandu` (count); rentang 3-5.175; median 1.674; n=270.
- Wilayah: 27/27; tahun: 2016-2025 (10); kategori: 0; cakupan grid 100.0%.
- Masalah: 10 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2016 = 4866.0 (batas [-1240.0, 4724.0]).

### balita_ditimbang_count

- Nilai: `jumlah_balita` (count); rentang 62-442.162; median 81.670; n=189.
- Wilayah: 27/27; tahun: 2019-2025 (7); kategori: 0; cakupan grid 100.0%.
- Masalah: 8 outlier IQR dalam grup tahun/kategori
- Contoh outlier: KABUPATEN BOGOR 2019 = 442162.0 (batas [-71677.75, 305928.25]).
