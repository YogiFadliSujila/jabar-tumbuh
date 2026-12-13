# 11 — Audit Fase 3b Tahap 1: Audit & Usulan

Status: **usulan, STOP & REVIEW**. Dokumen ini tidak mengubah kode, konfigurasi, atau UI.
Data: database hasil sync 2026-12-12 (`data_version=47`, 6.053 baris, 27 kab/kota).
Sumber angka: query langsung ke `core.observation`/`mart.*` dan artefak `notebooks/eda_phase3.md`, `notebooks/eda_robustness.md`, `notebooks/availability_matrix.md`.
Tujuan: menyiapkan Dashboard + 5 halaman tema + Metodologi sesuai `docs/10-INFORMATION-ARCHITECTURE.md`.

## 0. Ringkasan keputusan

- Chart lama: 8 instans chart + 4 tabel/kartu. **5 instans melanggar minimal satu butir Quality Gate** (sebagian serius, sebagian perlu perbaikan), 3 lolos dengan catatan, 2 duplikat/redundan.
- Tidak ada satu tahun pun yang memuat **22 dataset dengan seluruh kategori lengkap**. Irisan aman:
  - **2019–2024** untuk stunting + sebagian besar determinan (jendela analisis utama).
  - **2021–2023** untuk kehadiran 22 dataset (bukan seluruh kategori).
  - **2022–2024** untuk cascade K1/K4/K6 lengkap.
  - **2016–2018** untuk cakupan Fe1/Fe3 (denominator `ibu_hamil_count` mulai 2016).
  - **2019–2023** untuk BBLR absolut (2022 = tahun terakhir dengan n=26; 2023 hanya n=20).
- Slot diuji: 38 slot asli + 1 slot kualitas baru (S9). **30 approved, 9 rejected**. Rincian: G 8/8 approved; M 5/8; B 7/8; S 5/7 + S9; L 5/7.
- Dashboard: **7 chart** (maks. 2 per tema), ditambah strip KPI dan kartu insight.
- Temuan kualitas baru yang harus ditangani sebelum implementasi: **sanitasi 2025 = 100,00% di 27/27 wilayah** (artefak ceiling), **% posyandu aktif tidak reliabel** (2019 Kab. Cirebon 50.966,67%), **komplikasi per 100 = 20,0% by construction**, dan **cakupan Fe hanya 2016–2018** (bukan 2013–2018).

---

## 1. Audit chart yang sudah ada

Quality Gate (QG) mengacu `docs/06-CHART-CATALOG.md`: 1 pertanyaan, 2 temuan/INS, 3 uji hapus, 4 normalisasi, 5 encoding, 6 kejujuran (n/periode/sumbu), 7 flag, 8 keterbacaan, 9 tidak redundan, 10 dapat ditindaklanjuti.

| Halaman | Chart | ID katalog | Endpoint | Insight | Hasil QG | Temuan audit |
|---|---|---|---|---|---|---|
| `/` Ringkasan | Garis median + Q1/Q3 | C01 | `GET /api/v1/indicators/stunting_pct/trend` | INS-001, INS-002 | **Gagal QG7, QG9; sebagian QG2** | Endpoint **tidak memfilter flag**: 2014 memuat 2 nol `suspect_zero`, n=27, median 10,20; notebook (tanpa flag) n=25, median 10,43. Subtitle justru berbunyi "baris nol dikeluarkan". Chart yang sama diulang di `/peta`. |
| `/` Ringkasan | Bar perubahan 10 wilayah | C03 | `GET /api/v1/analytics/yearly-change?from=2019&to=2024` | INS-004 | **Sebagian QG5** | Bar kehilangan level awal/akhir; katalog meminta dumbbell/slope. Nilai 2019/2024 tidak ber-flag inti. |
| `/` Ringkasan | Kartu insight | C22 | `GET /api/v1/insights?status=validated` | INS-001…015 | Lolos (bukan chart) | Enam kartu; tidak ada masalah QG. |
| `/peta` | Koroplet 2024 + peringkat | C02 | `GET /api/v1/indicators/stunting_pct/map?year=2024` | INS-005 | **Sebagian QG1, QG6, QG7** | Hanya 2024, belum ada slider tahun; tidak ada pola abu-abu/hatch untuk sel tak tersedia; 2014 akan menampilkan nol sebagai 0% bila slider ditambahkan. |
| `/peta` | Garis median (duplikat) | C01 | `GET /api/v1/indicators/stunting_pct/trend` | INS-001 | **Gagal QG3, QG9** | Duplikat `/`; uji hapus gagal. Hapus dari halaman baru atau jadikan bagian G2. |
| `/ketimpangan` | CV + Gini + P90/P10 | C04 | `GET /api/v1/analytics/inequality?indicator=stunting_pct` | INS-002 | **Sebagian QG5, QG8** | Tiga indeks berbeda skala di satu sumbu-y; Gini/CV/P90-P10 saling menekan. Pecah menjadi small multiples atau indeks 2019=100. Query sudah mengecualikan flag. |
| `/layanan` | Bar 10 tingkat tertinggi | C08 | `GET /api/v1/analytics/burden-vs-rate?year=2024` | INS-005 | **Gagal QG2, QG5, QG9** | Bukan bubble persen×jumlah; judul "Tingkat stunting tertinggi" bukan pesan beban-vs-tingkat; pesan beban hanya ada di tabel. Ganti dengan bubble. |
| `/layanan` | Bar gap K1−K4 | C15 | `GET /api/v1/analytics/service-cascade?year=2024` | INS-012 | **Gagal QG2, QG5, QG7** | Endpoint tidak mengembalikan flag; 27 baris >100% tidak ditandai. INS-012 memakai n=27/gap 0,74 pp; tanpa >100% n=19/gap 1,72 pp — keduanya harus tampil. K6 tidak digambar. |
| `/layanan` | Tabel Fe1 vs Fe3 | C16 | `GET /api/v1/analytics/fe-coverage?year=2018` | INS-010 | **Sebagian QG2, QG5, QG7** | Hanya tabel, bukan chart; flag >100% tidak tampil; katalog menyebut 2013–2018, tetapi `mart.v_fe_coverage` hanya 2016–2018 karena `ibu_hamil_count` mulai 2016. |
| `/determinan` | Kartu insight | C22 | `GET /api/v1/insights?status=validated` | INS-006/007/008/009/011 | Tidak berlaku (bukan chart) | Tidak ada chart. Temuan null sebaiknya pindah ke Metodologi/Kualitas, bukan halaman tema. |
| `/kualitas` | Ringkasan konsistensi + tabel deviasi | C07 | `GET /api/v1/analytics/consistency/stunting` | INS-015 | **Sebagian QG2, QG5** | Judul masih topik, bukan kalimat temuan; katalog meminta scatter 45°, implementasi hanya metrik + tabel. Tabel alternatif sudah baik. |
| `/kualitas` | Tabel flag per dataset | C06/INS-015 | `GET /api/v1/data-quality` | INS-015 | Lolos (tabel kualitas) | Bukan chart; tetap dipertahankan di Metodologi. |
| `/eksplorer` | Tabel observasi | — | `GET /api/v1/observations` | — | Tidak berlaku | Tidak ada chart; tidak ada di peta halaman `docs/10`. Pertahankan sebagai akses sekunder atau pindahkan ke Metodologi. |
| `/metodologi` | Halaman statis | — | — | — | Tidak berlaku | Masih menyebut status chart lama; harus diperbarui ke 5 tema + dashboard. |

**Kesimpulan audit:** chart yang bisa dipertahankan dengan perbaikan: C01/C02 (G1/G2), C03 (G3), C04 (G6), C08 (G4), C15 (M1), C16 (M4 arsip), C07 (Metodologi). Duplikat C01 di `/peta` dihapus. C08 dan C15 harus diubah encoding/flags sebelum masuk produksi.

### 1.1 Cacat endpoint yang menghalangi halaman tema

| Endpoint | Masalah | Dampak |
|---|---|---|
| `/indicators/{key}/trend` | Tidak memfilter `suspect_zero`, `bad_denominator`, `denominator_volatility`, `over_100_invalid`; tidak mengembalikan jumlah flag | Tren 2014 salah (10,20 vs 10,43); tren BBLR/posyandu akan menampilkan nol sebagai 0%. |
| `/indicators/{key}/map` | Mengembalikan `flags` tetapi UI tidak memakainya; tidak ada dukungan kategori | G1 tidak bisa membedakan nol/tak tersedia; ANC K4 butuh kategori. |
| `/analytics/service-cascade` | Tidak mengembalikan `flags` | M1/C15 tidak bisa menandai 27 nilai >100%. |
| `/analytics/burden-vs-rate` | Tidak mengembalikan `flags` | G4 tidak bisa menandai baris ber-flag. |
| `/analytics/fe-coverage` | Mengembalikan `flags`, UI mengabaikan | M4 tidak menampilkan >100%. |
| Registri indikator | `meta.dataset` hanya 22 dataset mentah; view turunan belum terdaftar | Endpoint generik belum bisa melayani `underweight_pct`, `diare_per_1000`, `bblr_absolute`, rasio kapasitas, dll. |

---

## 2. Matriks ketersediaan 22 indikator × tahun (setelah flag)

Legenda sel: `n` = baris yang tersedia setelah `suspect_zero`, `negative`, `bad_denominator`, `denominator_volatility`, `over_100_invalid` dikeluarkan. `*` = kurang dari 27 × jumlah kategori (kategori belum lengkap). `+` = ada `over_100_target_estimate` (dipakai dengan label, tidak dipotong). `z` = ada baris `suspect_zero` yang dikeluarkan. `b` = `bad_denominator`. `v` = `denominator_volatility`. `r` = `number_format_repaired` (dipertahankan). `c` = artefak ceiling 100% (temuan baru, belum menjadi flag). `-` = tidak ada baris.

| Indikator | '05 | '06 | '07 | '08 | '09 | '10 | '11 | '12 | '13 | '14 | '15 | '16 | '17 | '18 | '19 | '20 | '21 | '22 | '23 | '24 | '25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `anc_visit_pct` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 54*+ | 54*+ | 54*+ | 81+ | 81+ | 81+ | 54*+ |
| `asi_eksklusif_count` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| `asi_eksklusif_pct` | - | - | - | - | - | - | - | - | - | - | - | - | - | 26*+z | 27+ | 27+ | 27 | 27 | 27+ | 27 | 27 |
| `balita_ditimbang_count` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 25*bv | 25*v | 27 | 27 | 27 |
| `bayi_lahir_count` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 26*v | 26*v | 27 | - | - |
| `bblr_pct` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 20*z | 26*z | 27 |
| `bidan_count` | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| `diare_balita_count` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| `gizi_buruk_by_category` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 81 | 81 | 81 | 81 | 81 | 81 | - |
| `ibu_hamil_count` | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| `imd_pct` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 27 | 27+ | 27 | 27 | 27 | 27 | 27 |
| `komplikasi_ibu_hamil_est` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 27 | - | - |
| `nakes_gizi_count` | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 24*z | 27 | 27 | 26*z | 27 | 27 | 27 | 27 |
| `persalinan_fasyankes_pct` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 27+ | 27+ | 27+ | 27+ | 27+ |
| `posyandu_aktif_count` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 25*z | 27 | 27 | 27 | 27 | 27 | 22*z |
| `posyandu_count` | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| `puskesmas_count` | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| `sanitasi_layak_pct` | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 26*z | 26*+z | 27 | 27 | 27 | 27 | 27 | 27c |
| `stunting_count` | - | - | - | - | - | - | - | - | - | 25*z | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| `stunting_pct` | - | - | - | - | - | - | - | - | - | 25*z | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | - |
| `tablet_fe_by_type` | 49*z | 50* | 50* | 52* | 52* | 52* | 52* | 52* | 54 | 54 | 54 | 54 | 54 | 54 | 27* | 27* | 27* | 27* | 27* | - | - |
| `underweight_bbu_count` | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 27 | 27 | 27 | 27 | 27 | 27r | 27 |

Catatan matriks:
- `stunting_pct` 2014: 2 nol `suspect_zero` (Sumedang, Indramayu) = **tidak tersedia**, bukan 0%; n=25.
- `bblr_pct` 2023: 7 nol `suspect_zero`; 2024: 1 nol. Jangan membaca penurunan 2023 sebagai perbaikan.
- `posyandu_aktif_count` 2019 dan 2025: nol `suspect_zero`; lihat catatan L2 — persentase turunannya tetap tidak reliabel.
- `sanitasi_layak_pct` 2025: 27/27 = 100,00% (min=max), belum ber-flag; ini artefak ceiling, bukan capaian.
- `tablet_fe_by_type` 2019–2023 hanya FE3 (27 baris), bukan dua jenis; 2005–2012 hanya 25–26 wilayah.
- `anc_visit_pct` 2019–2021 hanya K1+K4 (54 baris); 2022–2024 K1+K4+K6 (81); 2025 K1+K6 (54, K4 tidak ada).
- `*` pada `asi_eksklusif_pct` 2018 karena 1 nol `suspect_zero`; nilai lain 26.

### 2.1 Ketersediaan view turunan

| View turunan | '14 | '15 | '16 | '17 | '18 | '19 | '20 | '21 | '22 | '23 | '24 | '25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `v_underweight_pct` | - | - | - | - | - | 27 | 27 | 25* | 25* | 27 | 27 | 27 |
| `v_diare_per_1000` | - | - | - | - | - | 27 | 27 | 25* | 25* | 27 | 27 | 27 |
| `v_gizi_buruk_per_1000` | - | - | - | - | - | 81 | 81 | 75* | 75* | 81 | 81 | - |
| `v_fe_coverage` | - | - | 54 | 54 | 54 | 27* | 27* | 27* | 27* | 27* | - | - |
| `v_komplikasi_per_100` | - | - | - | - | - | 27 | 27 | 27 | 27 | 27 | - | - |
| `v_posyandu_active_pct` | - | - | - | - | - | 25* | 27 | 27 | 27 | 27 | 27 | 22* |
| `v_bblr_absolute` | - | - | - | - | - | 27 | 27 | 26* | 26* | 20* | - | - |

Rasio kapasitas (`v_capacity_ratios`): 2019–2024, 27 wilayah; pengecualian: `puskesmas_per_10000_balita` 2021/2022 n=25, `nakes_gizi_per_10000_balita` 2021 n=24, `posyandu_aktif_per_10000_balita` 2019 n=25/2021–2022 n=25. `bidan_per_1000_ibu_hamil` lengkap 27 sejak 2016.

### 2.2 Irisan tahun lintas-dataset

| Keperluan | Tahun aman | Catatan |
|---|---|---|
| Stunting + sebagian besar determinan | **2019–2024** | 27 wilayah; 2024 tahun terakhir stunting. |
| Semua 22 dataset hadir (≥1 baris) | **2021–2023** | Persalinan mulai 2021; komplikasi & bayi lahir berakhir 2023; Fe hanya FE3 2019–2023. |
| Semua 22 dataset + seluruh kategori | **tidak ada** | Fe1 berakhir 2018; persalinan mulai 2021 — tidak ada irisan. |
| Cascade K1+K4+K6 lengkap | **2022–2024** | K4 berakhir 2024; 2025 tidak punya K4. |
| Cakupan Fe1+Fe3 | **2016–2018** | Denominator `ibu_hamil_count` mulai 2016; FE1 berakhir 2018. |
| BBLR absolut lengkap | **2019–2023** | 2022 n=26 (tahun terakhir hampir lengkap); 2023 n=20. |
| Sanitasi + stunting + diare | **2019–2024** | 2025 sanitasi ceiling; jangan dipakai. |

**Keputusan:** jendela default untuk chart lintas-tema adalah **2019–2024**; detail 2024. Jangan memakai 2025 untuk stunting (tidak ada) atau sanitasi (ceiling). Untuk BBLR absolut gunakan 2022 sebagai tahun beban; 2023 hanya dengan penanda n=20.

---

## 3. Keselarasan `group` di `config/datasets.yaml`

Usulan nama group = nama tema (bukan role). `role` tidak berubah. #22 pindah dari `outcome` ke `layanan_pemantauan`.

| Seq | Key | Group sekarang | Group usulan | Role | Halaman |
|---:|---|---|---|---|---|
| 1 | `stunting_pct` | outcome | `status_gizi` | outcome | `/status-gizi` |
| 2 | `stunting_count` | outcome | `status_gizi` | outcome | `/status-gizi` |
| 3 | `gizi_buruk_by_category` | outcome | `status_gizi` | outcome | `/status-gizi` |
| 4 | `underweight_bbu_count` | outcome | `status_gizi` | outcome | `/status-gizi` |
| 5 | `ibu_hamil_count` | maternal | `ibu_hamil_persalinan` | denominator | `/ibu-hamil-persalinan` |
| 6 | `persalinan_fasyankes_pct` | maternal | `ibu_hamil_persalinan` | service | `/ibu-hamil-persalinan` |
| 7 | `tablet_fe_by_type` | maternal | `ibu_hamil_persalinan` | service | `/ibu-hamil-persalinan` |
| 8 | `anc_visit_pct` | maternal | `ibu_hamil_persalinan` | service | `/ibu-hamil-persalinan` |
| 9 | `komplikasi_ibu_hamil_est` | maternal | `ibu_hamil_persalinan` | determinant | `/ibu-hamil-persalinan` |
| 10 | `asi_eksklusif_pct` | infant | `bayi_asi` | determinant | `/bayi-asi` |
| 11 | `bblr_pct` | infant | `bayi_asi` | determinant | `/bayi-asi` |
| 12 | `asi_eksklusif_count` | infant | `bayi_asi` | determinant | `/bayi-asi` |
| 13 | `bayi_lahir_count` | infant | `bayi_asi` | denominator | `/bayi-asi` |
| 14 | `imd_pct` | infant | `bayi_asi` | determinant | `/bayi-asi` |
| 15 | `diare_balita_count` | environment | `sanitasi_infeksi` | determinant | `/sanitasi-infeksi` |
| 16 | `sanitasi_layak_pct` | environment | `sanitasi_infeksi` | determinant | `/sanitasi-infeksi` |
| 17 | `puskesmas_count` | capacity | `layanan_pemantauan` | capacity | `/layanan-pemantauan` |
| 18 | `posyandu_aktif_count` | capacity | `layanan_pemantauan` | capacity | `/layanan-pemantauan` |
| 19 | `bidan_count` | capacity | `layanan_pemantauan` | capacity | `/layanan-pemantauan` |
| 20 | `nakes_gizi_count` | capacity | `layanan_pemantauan` | capacity | `/layanan-pemantauan` |
| 21 | `posyandu_count` | capacity | `layanan_pemantauan` | capacity | `/layanan-pemantauan` |
| 22 | `balita_ditimbang_count` | outcome | `layanan_pemantauan` | denominator | `/layanan-pemantauan` |

Implikasi implementasi (sudah diterapkan di `0004`; pengetatan `0005` direncanakan):
- `0004` mengubah `grp` di `meta.dataset`; `0002` dibekukan dan generator memetakan grup tema baru ke grup lama agar `--check` tetap sah.
- `dataset_grp_check` dilonggarkan untuk menerima grup lama + baru; `0005` akan mengetatkan ke lima grup tema setelah UI tidak memakai grup lama.
- Jangan mengubah `role`; #22 tetap `denominator` meski pindah tema.
- Referensi UI ke `group` memakai nilai baru; route halaman mengikuti `docs/10`.

---

## 4. Uji kelayakan slot per halaman

Kode tingkat: **Inti** = insight tervalidasi, judul kalimat temuan; **Konteks** = deskriptif dengan kalimat temuan otomatis; **Kualitas** = keandalan data. Batas: 5–8 chart/halaman, ≤4 Konteks. Jumlah Inti **mengikuti data**: minimal 2 bila ada cukup insight tervalidasi; halaman boleh memiliki 1 Inti bila bukti terbatas, dengan catatan eksplisit. Jangan memaksakan status atau chart Inti.

Penyimpangan dari `docs/10` yang diusulkan: **M3** dan **S1** naik dari Konteks menjadi Inti karena ada temuan tren yang lolos uji; **L3** turun dari Inti menjadi Konteks karena rasio kapasitas confounded (INS-011) dan daftar sensitif ambang; **S9** ditambahkan sebagai chart Kualitas agar halaman Sanitasi tetap 5 chart.

### 4.1 Status Gizi (`/status-gizi`) — 8 chart

| ID | Pertanyaan | Tingkat | Kalimat temuan (angka dari data) | Indikator (termasuk turunan) | Jenis chart | n & periode | Batasan | Implikasi kebijakan | QG | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| G1 | Di mana stunting tinggi pada tahun terpilih? | Konteks | 2024: Kota Tasikmalaya 17,08%, Kota Cirebon 13,04%, Kab. Garut 11,67%; terendah Kab. Subang 1,60%; n=27. | `stunting_pct` | Koroplet + peringkat + slider tahun | 27; 2014–2024 (default 2024; 2014 n=25) | Data administratif; batas BIG hanya visualisasi; bukan prevalensi survei. | Menandai wilayah tingkat tinggi; keputusan alokasi perlu melihat beban (G4). | 10/10 | approved |
| G2 | Bagaimana tren stunting provinsi dan seberapa stabil? | Inti | Median 7,60% (2019) → 3,58% (2024), −4,02 pp; rata-rata berbobot **bobot tetap 2019** 6,93% → 4,97%; 2020 +2,54 pp; n=27/tahun. **2024: penimbangan turun 6,8% vs 2023; angka 2024 diduga undercount, tandai di chart.** | `stunting_pct` + `balita_ditimbang_count` (bobot tetap 2019) | Garis median + pita IQR + garis berbobot; anotasi 2020 & 2024 | 27; 2019–2024 (2014–2024 opsional; 2014 n=25; berbobot 2021 n=25) | Data administratif; guncangan 2020; denominator berbobot ber-flag; bobot tetap 2019; 2024 diduga undercount. | Tren provinsi membaik, tetapi lonjakan 2020, penurunan penimbangan 2024, dan disparitas menunjukkan perbaikan belum merata. | 10/10 setelah endpoint memfilter flag | approved (INS-001) |
| G3 | Siapa membaik/memburuk paling banyak 2019→2024? | Inti | 21/27 membaik, 6 memburuk; median −2,17 pp; Pangandaran −19,72 pp (21,67→1,95), Indramayu −12,90; Garut +6,87 (4,80→11,67), Kota Tasikmalaya +6,13. | `stunting_pct` | Dumbbell/slope awal→akhir | 27; 2019 dan 2024 | Dua titik waktu; perubahan ekstrem bisa revisi/metode. | Pantau 6 wilayah yang memburuk; validasi lapangan untuk perubahan ekstrem. | 10/10 | approved (INS-004) |
| G4 | Prioritas: tingkat tinggi atau beban besar? | Inti | 2024: Kota Tasikmalaya 17,08%/7.190 kasus; Kab. Garut 11,67%/21.806; Kab. Bandung 8,87%/21.362; Bogor 1,91%/7.722; top-5 tingkat ∩ beban = Garut, Sukabumi, Tasikmalaya; n=27. **2024: penimbangan turun 6,8% vs 2023; jumlah kasus diduga undercount. Alternatif 2023: Garut 9,62%/17.805; Sukabumi 7,48%/14.671; Cirebon 7,97%/13.353.** | `stunting_pct`, `stunting_count` | Bubble x=persen, y=jumlah, ukuran=jumlah; tombol tahun 2023/2024 | 27; 2024 (label undercount) dan 2023 (pembanding) | `stunting_count` bergantung cakupan penimbangan; bukan populasi balita; bayi lahir 2024 tidak tersedia. | Dua daftar prioritas: prevalensi tinggi vs jumlah anak terbanyak; gunakan 2023 bila butuh beban yang tidak tertekan penimbangan 2024. | 10/10 | approved (INS-005) |
| G5 | Seberapa andal data stunting per wilayah-tahun? | Kualitas | 297 sel (27×11); 2 sel 2014 tidak tersedia (Sumedang, Indramayu = 0); 8 outlier IQR; 2020 naik di 19/27. | `stunting_pct` + flag | Heatmap wilayah×tahun; abu-abu/hatch untuk tak tersedia; penanda flag | 27; 2014–2024 (2014 n=25) | Flag adalah screening, bukan vonis; outlier IQR. | Jangan mengisi sel kosong dengan 0; sel 2014 dan lonjakan 2020 harus terlihat. | 10/10 | approved (INS-003/015) |
| G6 | Apakah kesenjangan antardaerah menyempit? | Inti | CV 0,525→0,744; Gini 0,2675→0,3851; P90/P10 3,09→5,68 (2019→2024), meski median turun. | `stunting_pct`; CV/Gini/P90-P10 | Boxplot per tahun + panel indeks | 27; 2019–2024 | n=27; Gini bias pada n kecil; ukuran relatif. | Median turun tidak menutup gap; alokasi ke wilayah ekor atas. | 10/10 | approved (INS-002) |
| G7 | Bagaimana gizi buruk per kategori per 1.000 balita ditimbang? | Konteks | Median 2024: gizi kurang 38,6; kurus 78,6; pendek 45,6 per 1.000; kurus tertinggi Kota Cirebon 171,0; n=27/kategori. | `gizi_buruk_by_category` + `balita_ditimbang_count` (per 1.000) | Small multiples 3 kategori | 27; 2019–2024 (2021/2022 n=25; 3 kategori) | Kategori tidak saling eksklusif; denominator penimbangan; lonjakan 2020. | Baca kategori bersama, jangan dijumlahkan; fokus kurus/pendek. | 9/10 (QG9: "pendek" beririsan dengan stunting) | approved Konteks |
| G8 | Wilayah mana yang menyimpang dari pola underweight–stunting? | **Konteks** | Panel 2019–2024 rho two-way 0,368 (95% CI [0,2049; 0,5343]; n=160; efek sedang; CI lebar 0,33). Cross-section 2024: regresi OLS; **4 wilayah |z residual| ≥1,5**: Garut (+2,34) dan Kota Tasikmalaya (+2,30) stunting di atas pola; Kota Banjar (−1,74) dan Kota Cimahi (−1,55) di bawah pola. | `mart.v_underweight_pct` vs `stunting_pct` | Scatter + garis OLS + residual; **bukan chart determinan** | 27; 2024 (panel 160 pasangan 2019–2024) | BB/U dan TB/U diukur pada anak yang sama; ekologis; penyimpangan dapat mencerminkan cakupan/pengukuran; sebagian beririsan dengan `series_break`. | Konteks untuk validasi pengukuran, bukan klaim sebab-akibat atau prioritas gizi. | 9/10 (QG2) | approved **Konteks** (INS-006) |

### 4.2 Ibu Hamil dan Persalinan (`/ibu-hamil-persalinan`) — 5 chart

| ID | Pertanyaan | Tingkat | Kalimat temuan (angka dari data) | Indikator (termasuk turunan) | Jenis chart | n & periode | Batasan | Implikasi kebijakan | QG | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| M1 | Di mana layanan ibu hamil "bocor"? | Inti | Median 2024 K1 94,74%, K4 93,68%, K6 88,37%; gap K1−K4 0,74 pp, K4−K6 2,99 pp; gap K1−K4 terbesar Kota Cirebon 5,22 pp, Pangandaran 4,81; n=27; tanpa nilai >100%: n=19, gap 1,72 pp. | `anc_visit_pct` K1/K4/K6; gap turunan | Cascade/slope per wilayah; sorot gap | 27; 2022–2024 (K6 lengkap); detail 2024 | Nilai >100% adalah target estimate; K4 berakhir 2024; ada anomali K1<K4 (Kota Bandung −30,37). | Fokus pada gap K4→K6 dan wilayah gap K1→K4 besar; bukan klaim krisis cascade provinsi. | 9/10 (QG7: flag >100% wajib tampil) | approved (INS-012, revisi n) |
| M2 | Bagaimana tren K1 dan K4 serta selisihnya? | Konteks | Median K1 105,30%→94,74%; K4 96,80%→93,68% (2019→2024); gap K1−K4 7,60→0,74 pp; tanpa >100%: K1 98,0→85,6; gap 4,2→1,72 pp; n=27 (clean 5–19). | `anc_visit_pct` K1/K4; gap turunan | Dua garis + panel gap | 27; 2019–2024 | >100% target estimates; 2025 tidak punya K4; n clean kecil. | Cakupan absolut turun; gap menyempit karena K1 turun lebih cepat. | 9/10 (QG7) | approved Konteks |
| M3 | Bagaimana cakupan persalinan di fasyankes? | Inti | Median 99,50% (2021)→88,47% (2024), −11,03 pp; **median perubahan per wilayah −8,14 pp, 18/27 turun**; 2023→2024 −7,64 pp, 16/27 turun; tanpa >100% 96,10→85,70; 2024 tertinggi Kota Bekasi 104,36%; n=27. | `persalinan_fasyankes_pct` | Peta 2024 + peringkat + tren | 27; 2021–2025 (detail 2024) | Kolom `satuan` API salah (ORANG); >100% target estimates; baseline 2021; penurunan 2024 perlu verifikasi pelaporan. | Penurunan cakupan tercatat perlu investigasi; jangan hanya membaca capaian target dan jangan klaim tren tanpa validasi 2024. | 9/10 (QG7/QG6) | approved Inti (INS baru, caveat 2024) |
| M4 | Seberapa besar gap cakupan Fe1 vs Fe3? | Konteks | Median 2018 FE1 100,67%, FE3 94,91%, gap 7,48 pp; 0/27 FE3>FE1; cakupan hanya 2016–2018 karena denominator mulai 2016. | `tablet_fe_by_type` + `ibu_hamil_count` (`mart.v_fe_coverage`) | Dumbbell/bar per wilayah; label arsip | 27; 2016–2018 | Arsip; >100% target estimates; FE1 berakhir 2018. | Evaluasi distribusi Fe3; bukan indikator kinerja terkini. | 9/10 (QG2/QG7) | approved Konteks (arsip) |
| M5 | Berapa komplikasi per 100 ibu hamil? | Konteks→rejected | Median per 100 = 20,0% setiap tahun 2019–2023; 2023 range 19,993–20,008 (8 nilai unik); 2020–2022 ada outlier 26–30% akibat penyebut; dataset adalah perkiraan 20% dari ibu hamil. | `komplikasi_ibu_hamil_est` + `ibu_hamil_count` | Bar/rank (tidak dibuat) | 27; 2019–2023 | Hampir konstan by construction; bukan kejadian aktual. | Tidak ada sinyal substantif; hanya asumsi perencanaan. | Gagal QG2/QG5/QG10 | rejected |
| M6 | Apakah persalinan fasyankes berkaitan dengan BBLR? | Inti jika valid→rejected | Two-way rho −0,138 (n=127); tanpa >100% n=100, rho −0,397; hasil tidak robust; p-value dihapus. | `persalinan_fasyankes_pct`, `bblr_pct` | Scatter (tidak dibuat) | 127/100; 2021–2025 | Flag >100%; ekologis; kualitas layanan tidak tersedia. | Jangan klaim hubungan; butuh data kualitas layanan. | Gagal QG2 | rejected |
| M7 | Bagaimana porsi beban ibu hamil per wilayah? | Konteks | Kab. Bogor 11,30% dari total 835.669 ibu hamil 2024; Kab. Bandung 7,52%; Garut 6,49%; top-5 = 37,1%; n=27. | `ibu_hamil_count`; share turunan | Bar horizontal share | 27; 2024 | Share mencerminkan populasi, bukan kebutuhan; tanpa denominator sasaran. | Beban absolut terkonsentrasi di wilayah berpopulasi besar; alokasi perlu mempertimbangkan kebutuhan. | 9/10 (QG3/QG10 lemah) | approved Konteks (deskriptif) |
| M8 | Apakah K4 berkaitan dengan stunting? | Inti jika valid→rejected | Two-way rho −0,069; cross-section 2024 −0,165; n=162; p-value dihapus. | `anc_visit_pct` K4 + `stunting_pct` | Scatter (tidak dibuat) | 162; 2019–2024 | Ekologis; cakupan bukan kualitas. | Jangan klaim K4 sebagai penjelas tunggal. | Gagal QG2 (INS-009) | rejected |

### 4.3 Bayi dan Pemberian ASI (`/bayi-asi`) — 7 chart

| ID | Pertanyaan | Tingkat | Kalimat temuan (angka dari data) | Indikator (termasuk turunan) | Jenis chart | n & periode | Batasan | Implikasi kebijakan | QG | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 | Bagaimana tren ASI eksklusif? | Konteks | Median 66,77% (2019)→80,36% (2024)→87,55% (2025); +13,59 pp 2019→2024; 4 nilai >100% 2018–2023; n=27 (2018 n=26). | `asi_eksklusif_pct` | Peta 2024 + peringkat + tren | 27; 2018–2025 | Denominator tidak tersedia; >100% target estimates; 2018 low base. | Tren positif; validasi denominator sebelum klaim capaian. | 9/10 (QG7) | approved Konteks |
| B2 | Apakah IMD berkaitan dengan ASI eksklusif? | Inti | Two-way rho 0,197 dengan 95% CI [0,0049; 0,3556] (n=189); tanpa >100% 0,224 (n=185); pooled 0,241; 2019–2025. | `imd_pct` + `asi_eksklusif_pct` | Scatter + rho/CI | 189; 2019–2025 | Ekologis; keduanya praktik yang dilaporkan; bukan sebab-akibat; efek lemah. | Wilayah IMD rendah cenderung ASI rendah; paket promosi menyusui digabung. | 10/10 | approved Inti (INS baru) |
| B3 | Bagaimana tren dan peringkat BBLR? | Konteks | Median 3,00% (2019)→3,27% (2024); range 1,07–7,10%; 7 nol 2023 + 1 nol 2024 (tidak tersedia) → 2023 n=20, 2024 n=26. | `bblr_pct` | Tren + peringkat | 27; 2019–2025 (2023 n=20; 2024 n=26) | Nol `suspect_zero`; celah pelaporan; administratif. | Jangan baca penurunan 2023 sebagai perbaikan; 7 wilayah tidak melapor. | 9/10 (QG7) | approved Konteks |
| B4 | Berapa beban BBLR absolut? | Inti | Median 707,4 (2019)→664,3 (2022); total 2022 20.078 bayi; top-5 42,3% (Sukabumi 1.925, Bogor 1.905, Garut 1.724, Bandung 1.637, Cianjur 1.297); 2023 n=20. | `bblr_pct` × `bayi_lahir_count` (`mart.v_bblr_absolute`) | Bar/trend absolut + top wilayah | 27 (2019–2020), 26 (2021–2022), 20 (2023); 2019–2023 | Persen × bayi lahir; 2023 tidak lengkap; denominator volatility. | Beban absolut terkonsentrasi; alokasi pakai jumlah, bukan hanya persen. | 10/10 | approved Inti (INS baru) |
| B5 | Apakah ASI/IMD/BBLR berkaitan dengan stunting? | Inti jika valid→rejected | ASI two-way −0,143; IMD +0,040; BBLR +0,030; n=188/162/154; tidak robust; p-value dihapus. | `asi_eksklusif_pct`, `imd_pct`, `bblr_pct`, `stunting_pct` | Scatter berfaset (tidak dibuat) | 154–188; 2019–2025 | Ekologis; flag; banyak uji. | Jangan jadikan praktik bayi sebagai prediktor tunggal. | Gagal QG2 (INS-007/014) | rejected |
| B6 | Apakah persentase ASI konsisten dengan jumlah ASI? | Kualitas | Implied denominator median 13.532; rasio terhadap bayi lahir median 0,666 (P10 0,347; P90 1,003); CV 1,44; n=189 (132 dengan births). | `asi_eksklusif_pct`, `asi_eksklusif_count`, `bayi_lahir_count`; implied denominator | Scatter implied denominator vs births (log) | 189; 2019–2025 | Denominator resmi tidak ada; implied; bukan validasi definitif. | Tandai ketidakpastian denominator ASI; jangan bandingkan wilayah tanpa catatan. | 8/10 (QG2 kualitas) | approved Kualitas |
| B7 | Bagaimana tren jumlah bayi lahir? | Konteks | Total 917.473 (2019)→788.697 (2023), −14,0%; n=27/26; denominator BBLR/IMD. | `bayi_lahir_count` | Garis total + n | 27; 2019–2023 | Denominator; 2021–2023 volatility; bukan populasi. | Penurunan denominator mengubah beban absolut; baca bersama B4. | 10/10 | approved Konteks |
| B8 | Bagaimana profil praktik bayi per wilayah? | Konteks | 128 sel lengkap 2019–2023 (27 wilayah; 2023 hanya 20); z-score ASI/IMD/BBLR (BBLR dibalik). | `asi_eksklusif_pct`, `imd_pct`, `bblr_pct`; z-score | Heatmap z-score | 128; 2019–2023 | z-score antar-indikator; 2023 missing; bukan klaster. | Melihat wilayah dengan praktik lemah bersamaan; bukan tipologi. | 9/10 (QG8/QG9) | approved Konteks |

### 4.4 Sanitasi dan Infeksi (`/sanitasi-infeksi`) — 5 chart

| ID | Pertanyaan | Tingkat | Kalimat temuan (angka dari data) | Indikator (termasuk turunan) | Jenis chart | n & periode | Batasan | Implikasi kebijakan | QG | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Bagaimana tren dan ketimpangan sanitasi layak? | Inti | Median 62,29% (2014)→95,78% (2024), +33,49 pp; **gap 100−x turun 37,71→4,22 pp**; kenaikan terbesar **2020→2021 +6,39 pp** (2019→2021 +12,29 pp), setelah itu melambat; 2 nilai 2019 >100% (maks 173%); 2025 semua 100,00% (artefak ceiling). | `sanitasi_layak_pct`; gap 100−x | Peta 2024 + peringkat + tren 2014–2024 | 27; 2014–2024 (2018/2019 n=26; 2025 27c) | 2025 ceiling; >100%; **data administratif, bisa mencerminkan perubahan definisi/pelaporan**. | Capaian membaik dan gap absolut menyempit; lonjakan 2020–2021 dan 2025 tidak boleh dipakai sebagai bukti kinerja. | 9/10 (QG7: flag ceiling baru) | approved Inti (INS baru) |
| S2 | Bagaimana beban diare per 1.000 balita ditimbang? | Konteks | Median 125,4 (2019)→85,4 (2024); tertinggi Kota Cirebon 292,2, Kota Sukabumi 226,3; 2021/2022 n=25 (bad denominator). | `diare_balita_count` + `balita_ditimbang_count` (`mart.v_diare_per_1000`) | Peta 2024 + peringkat + tren | 27; 2019–2025 (2021/2022 n=25) | Kasus dilayani, bukan incidence; denominator ber-flag. | Sinyal beban layanan; bukan prevalensi diare. | 9/10 (QG7) | approved Konteks |
| S3 | Apakah sanitasi berkaitan dengan stunting? | Inti jika valid→rejected | Two-way rho +0,068 dengan 95% CI [−0,0852; 0,2075]; pooled −0,248; within −0,337; n=293; sinyal hilang saat kontrol tahun. | `sanitasi_layak_pct`, `stunting_pct` | Scatter (tidak dibuat) | 293; 2019–2024 | Ekologis; definisi sanitasi. | Jangan klaim sanitasi sebagai penjelas tunggal. | Gagal QG2 (INS-008) | rejected |
| S4 | Apakah sanitasi berkaitan dengan diare? | Inti jika valid→rejected | Two-way rho +0,013; pooled −0,092; within −0,179; n=184; tidak konsisten; p-value dihapus. | `sanitasi_layak_pct`, `diare_balita_count`/`balita_ditimbang_count` | Scatter (tidak dibuat) | 184; 2019–2024 | Kasus dilayani; denominator; ekologis. | Jangan klaim jalur sanitasi→diare. | Gagal QG2 | rejected |
| S5 | Wilayah mana yang perlu prioritas WASH? | Inti (label **Prioritas WASH, deskriptif**) | Kuadran sanitasi terendah × stunting tertinggi 2024 (tertile): Garut 91,34%/11,67%; Kab. Tasikmalaya 75,62%/9,20%; Kota Bandung 69,46%/8,85%; Kota Tasikmalaya 34,56%/17,08%; 2 wilayah (Kab./Kota Tasikmalaya) juga 2023. | `sanitasi_layak_pct`, `stunting_pct`; quadrant turunan | Kuadran dengan ambang tertile | 27; 2024 (robustness 2023) | Deskriptif bersama, bukan kausal; sensitif ambang; median split menyesatkan karena skewed. | 4 wilayah prioritas 2024, 2 konsisten; validasi lapangan sebelum alokasi. | 9/10 (QG2/QG6/QG7) | approved Inti (INS baru; label prioritas) |
| S6 | Bagaimana tren sanitasi dan diare berdampingan? | Konteks | Sanitasi 62,29→95,78 (2014→2024); diare per 1.000 125,4→85,4 (2019→2024), tetapi 2023 naik 97,1; arah tidak konsisten. | `sanitasi_layak_pct`, `diare_balita_count`/`balita_ditimbang_count` | Dua small multiples (sumbu terpisah) | 27/25; 2014–2024 / 2019–2024 | Unit berbeda; tanpa sumbu ganda; 2025 sanitasi dikecualikan. | Dua tren terpisah; bukan bukti sebab-akibat. | 9/10 | approved Konteks |
| S7 | Apakah diare memediasi sanitasi–stunting? | Inti jika valid→rejected | Tidak ada asosiasi robust sanitasi–stunting atau sanitasi–diare; mediasi tidak dapat diuji; p-value dihapus. | `sanitasi_layak_pct`, `diare_balita_count`, `stunting_pct` | Matriks kecil (tidak dibuat) | 2019–2024 | Ekologis; data layanan; banyak uji. | Jangan klaim mediasi. | Gagal QG2 | rejected |
| S9 | Apakah data sanitasi 2025 dapat dipakai? | Kualitas | 2025: 27/27 wilayah = 100,00% (min=max=100); 2 nilai 2019 >100% (maks 173%); 1 nol 2018/2019; 24 nilai desimal koma. | `sanitasi_layak_pct` + flag; `ceiling_100` baru | Deret waktu dengan penanda anomali/heatmap | 324 baris; 2014–2025 | Ceiling belum masuk sistem flag; perlu verifikasi sumber. | Tandai 2025 tidak dapat dipakai; perbaiki definisi/verifikasi sumber. | 10/10 (kualitas) | approved Kualitas (slot baru) |

### 4.5 Layanan dan Pemantauan (`/layanan-pemantauan`) — 5 chart

| ID | Pertanyaan | Tingkat | Kalimat temuan (angka dari data) | Indikator (termasuk turunan) | Jenis chart | n & periode | Batasan | Implikasi kebijakan | QG | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Apakah kapasitas tenaga/fasilitas sebanding beban? | Inti | Median tenaga gizi per 10.000 balita 6,73 (2019)→13,35 (2024), +98%; puskesmas 3,70→4,51; bidan per 1.000 ibu hamil 29,42→46,24; posyandu aktif per 10.000 111,5→211,1 (2019 n=25). | `mart.v_capacity_ratios` 4 indikator | Small multiples garis 2019–2024 | 27 (2021/2022 n=24/25 untuk sebagian) | Rasio memakai denominator penimbangan; jumlah fasilitas bukan kualitas; flag 2021/2022. | Kapasitas tenaga gizi meningkat; bukan bukti kecukupan atau kualitas. | 9/10 (QG2/QG10) | approved Inti (INS baru) |
| L2 | Seberapa aktif posyandu? | Inti→rejected | 2019 Kab. Cirebon 50.966,67% (1.529 aktif/3 total); 2020 16/27 = 100%; 2024 14/27 = 100%; 2025 median 15,53% (5 wilayah 0% flagged). | `posyandu_aktif_count` / `posyandu_count` (`mart.v_posyandu_active_pct`) | Bar/rank (tidak dibuat) | 27; 2019–2025 | Denominator mismatch/ceiling; tidak reliabel. | Jangan pakai % aktif sebagai KPI sampai denominator diverifikasi. | Gagal QG7/QG2 | rejected |
| L3 | Wilayah mana yang beban tinggi–kapasitas rendah? | Konteks | **2023, kedua sumbu tahun sama.** Aturan median: **27 dari 27 wilayah** (Tasikmalaya 2022 dan Indramayu 2021 ber-flag; 2023 tidak). p75 beban **5.514** & p25 kapasitas **1,176 per 1.000 bayi lahir**: **Kab. Bogor 6.231/0,94** dan **Kab. Bandung 13.321/1,01**. Uji kepekaan 3× year-over-year: **26 wilayah** (Tasikmalaya 2023 keluar); prioritas sama. **Kab. Bogor 6.231 adalah angka sesudah patahan 2022→2023; tandai `series_break` dan jangan membacanya sebagai penurunan nyata.** | `stunting_count` + `puskesmas_per_1000_births` | Kuadran tahun 2023 | 27 dari 27 (default); 26 pada uji 3×; 2023 | Bayi lahir ≠ populasi balita; sensitif ambang; bukan kausal; Bogor pasca-patahan. | Daftar prioritas operasional, bukan klaim kekurangan puskesmas; tulis 27/27 default, 26/27 uji 3×, dan penanda Bogor. | 8/10 (QG2/QG10) | approved Konteks |
| L4 | Bagaimana tren balita ditimbang? | Inti | **Median tahunan 27 wilayah (bukan total): 108.122 (2019)→92.647 (2023)→74.120 (2024)**; **median perubahan per wilayah −6,7% (2019→2023; 23/27 turun)** dan −14,9% (2019→2024; 26/27 turun); total 3.175.075→2.636.149 (−17,0%). 2024 turun tajam dan **diduga** pelaporan belum lengkap (belum ada konfirmasi sumber); **jumlah tercatat, bukan cakupan**. | `balita_ditimbang_count` | Garis median + n; anotasi 2021 & 2024 | 27; 2019–2023 (2024 diduga belum lengkap; 2021/2022 n=25) | Proxy; tanpa populasi balita; denominator flags; 2024 belum terverifikasi. | Pantau penimbangan, tetapi jangan klaim partisipasi; validasi 2024 sebelum dipakai sebagai tren. | 9/10 (QG7) | approved Inti (INS baru, caveat 2024) |
| L5 | Bagaimana profil kapasitas per wilayah? | Konteks | 155 sel lengkap 2019–2024 (27 wilayah; 2019 n=25, 2021 n=24, 2022 n=25); 4 indikator z-score. | `mart.v_capacity_ratios` | Heatmap z-score | 155; 2019–2024 | z-score; missing; bukan ukuran kualitas. | Melihat wilayah dengan kapasitas rendah di beberapa indikator; bukan tipologi. | 9/10 | approved Konteks |
| L6 | Apakah posyandu aktif/nakes gizi berkaitan dengan stunting? | Inti jika valid→rejected | Posyandu two-way −0,122; nakes −0,004; n=160/157; tidak robust; p-value dihapus. | `posyandu_active_pct`, `nakes_gizi_per_10000_balita`, `stunting_pct` | Scatter (tidak dibuat) | 2019–2024 | Denominator; ekologis. | Jangan klaim kapasitas sebagai penjelas. | Gagal QG2 (INS-011/018) | rejected |
| L7 | Bagaimana tren stok puskesmas dan posyandu? | Konteks | Puskesmas total 1.050 (2016)→1.106 (2024), +5,3%; posyandu 51.035→53.405, +4,6%; n=27/tahun. | `puskesmas_count`, `posyandu_count` | Dua garis/small multiples total | 27; 2016–2024 | Jumlah stok; bukan kualitas/akses. | Pertumbuhan fasilitas lambat; baca bersama rasio L1. | 9/10 (QG10) | approved Konteks |

### 4.6 Rekapitulasi slot

| Halaman | Approved | Rejected | Inti | Konteks | Kualitas | Total chart |
|---|---:|---:|---:|---:|---:|---:|
| Status Gizi | 8 | 0 | 4 | 3 | 1 | 8 |
| Ibu Hamil dan Persalinan | 5 | 3 | 2 | 3 | 0 | 5 |
| Bayi dan ASI | 7 | 1 | 2 | 4 | 1 | 7 |
| Sanitasi dan Infeksi | 5 | 3 | 2 | 2 | 1 | 5 |
| Layanan dan Pemantauan | 5 | 2 | 2 | 3 | 0 | 5 |
| **Total** | **30** | **9** | **12** | **15** | **3** | **30** |

Slot rejected: M5, M6, M8, B5, S3, S4, S7, L2, L6. Semua alasan ada di tabel halaman; hasil nihil tetap dicatat.

---

## 5. Usulan Dashboard

**Komposisi final 2026-12-13:** **G1, G2, G4, M1, B1, S1, L3** (7 chart). Status Gizi memakai pengecualian eksplisit **maks. 3** (G1, G2, G4); tema lain maks. 2. **G3 tetap di Status Gizi**, **B2 tidak masuk Dashboard**, **L4 tetap di Layanan** dengan label "jumlah tercatat, bukan cakupan". L3 memakai tahun terbaru `bayi_lahir_count` yang lengkap dan label "bayi lahir ≠ populasi balita". **G4 dan L3 default 2023**; 2024 hanya opsi dengan peringatan “diduga undercount” (penimbangan −6,8% vs 2023; bayi lahir 2024 tidak tersedia). Tahun selalu tampil di subjudul.

Aturan: hanya chart yang sudah ada di halaman tema; setiap chart punya tautan "Lihat detail →". Skor 1-5 untuk **bukti** (INS/ukuran efek/n), **cakupan** (tahun & wilayah), **relevansi** (keputusan), **non-redundan** (pesan unik). Skor adalah penilaian, bukan angka data.

| Peringkat | Chart | Tema | Bukti | Cakupan | Relevansi | Non-redundan | Total | Alasan |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | G2 Tren median + IQR | Gizi | 5 | 5 | 5 | 4 | **19** | INS-001; 2019-2024; 27 wilayah; pesan utama. |
| 2 | G4 Bubble tingkat vs beban | Gizi | 5 | 3 | 5 | 5 | **18** | INS-005; 2024 dengan label undercount + pembanding 2023; mengubah cara memprioritaskan. |
| 3 | B1 Tren ASI eksklusif | Bayi | 4 | 5 | 4 | 5 | **18** | 2019-2025; tren +13,59 pp; 4 nilai >100% ditandai. |
| 4 | S1 Tren + gap sanitasi | Sanitasi | 4 | 5 | 4 | 5 | **18** | 2014-2024; gap 100−x turun; 2025 ceiling ditandai. |
| 5 | G1 Peta + peringkat | Gizi | 4 | 4 | 4 | 5 | **17** | INS-005; 2024; pola spasial, bukan duplikat G4. |
| 6 | M1 Cascade K1→K4→K6 | Maternal | 4 | 3 | 4 | 5 | **16** | INS-012; 2022-2024; gap K4→K6. |
| 7 | L3 Kuadran beban-kapasitas | Layanan | 3 | 3 | 5 | 5 | **16** | 2023; n=27 default (aturan median), n=26 pada uji 3×; label prioritas + ADR-012; Bogor 6.231 ditandai pasca-patahan; bukan kausal. |

Komposisi: Gizi **3** (pengecualian), Maternal 1, Bayi 1, Sanitasi 1, Layanan 1 — total **7 chart**.

- **D0 strip KPI (5):** median stunting **2023 3,40% (n=27, tahun lengkap terakhir)**; perubahan 2019→2023 −4,20 pp; CV 2023 0,646; ASI 2024 80,36% (n=27); persalinan 2024 88,47% (n=27, label tercatat). Catatan kecil: stunting 2024 = 3,58%, penimbangan turun 6,8% vs 2023 sehingga **diduga undercount**; jangan dijadikan headline tanpa catatan.
- **D8 kartu insight (3–6):** INS-001, INS-002, INS-004, INS-005, INS-012, INS-020 (sanitasi) — hanya status `validated`.
- **D9 ringkasan kualitas data:** tautan ke `/metodologi`; tampilkan 27 nol, 173 >100%, 2 `bad_denominator`, **4 `denominator_volatility`** (2 balita + 2 bayi lahir), 27 `ceiling_100`, dan temuan posyandu.
- Chart yang **tidak** dipromosikan: G3 (tetap Status Gizi), B2 (tetap Bayi), L1/L4 (Layanan; L4 berlabel “jumlah tercatat”), C13/C19 (rejected), S5 (prioritas WASH di halaman Sanitasi).

---

## 6. Prasyarat implementasi (status per 2026-12-13)

1. **Selesai (2a):** endpoint tren/summary/map flag-aware + `n_total`/`n_excluded`/`flags`; endpoint analitik mengirim flags.
2. **Selesai (2a):** flag pada `service-cascade`, `burden-vs-rate`, `fe-coverage`; UI belum menampilkan (2c).
3. **Belum (2c):** pola sel tak tersedia di peta/heatmap (abu-abu/hatch), bukan 0%.
4. **Selesai (2b):** registri `meta.derived_indicator` + endpoint generik untuk 13 indikator turunan.
5. **Selesai (2b):** `ceiling_100` di normalize + backfill sanitasi 2025; `% posyandu aktif` ditolak sebagai KPI (bukan flag baru).
6. **Selesai (dokumen):** katalog C16 dikoreksi menjadi **2016–2018**.
7. **Belum (2c):** hapus duplikasi C01 di `/peta`; peta menjadi G1 dengan slider tahun.
8. **Wajib di 2c:** tanpa CSV/unduhan mentah; atribusi + tanggal sync; tautan Ketentuan Penggunaan; non-komersial.
9. **Belum:** perbarui `docs/06`/`docs/07` agar merujuk `docs/10` dan status baru.

---

## 7. Usulan entri `agent/INSIGHT_LOG.md`

Entri baru di bawah ini adalah hasil uji Fase 3b. Status `validated` berarti lolos uji ketahanan; `rejected` berarti hasil nihil/tidak layak chart. Per 2b, INS-007/008/009/011 (korelasi panel) diturunkan menjadi `candidate` dan p-value dihapus sampai bootstrap per wilayah selesai; INS-006 tetap `validated` karena CI bootstrap tidak mencakup 0.

### INS-016 — Cakupan persalinan fasyankes tercatat turun 11,03 poin persen (2021→2024), tetapi 2024 perlu verifikasi
- Status: validated
- Pertanyaan: Bagaimana cakupan persalinan di fasyankes?
- Data/indikator: `persalinan_fasyankes_pct`, 2021–2025, 27 wilayah.
- Metode: median per tahun; 2021→2024; median perubahan per wilayah; ulangi tanpa `over_100_target_estimate`.
- Hasil: median **99,50% → 88,47%** (−11,03 pp); **median perubahan per wilayah −8,14 pp, 18/27 turun**; 2023→2024 −7,64 pp, 16/27 turun; tanpa >100% **96,10% → 85,70%** (−10,40 pp; n=15→22); 27 nilai >100% tersebar 2021–2025; 2024 tertinggi Kota Bekasi 104,36%.
- Uji ketahanan: arah turun konsisten dengan/tanpa nilai >100%; penurunan 2024 tersebar di 16/27 wilayah.
- Batasan: satuan API salah (ORANG); nilai >100% target estimate; baseline 2021; 2024 bisa mencerminkan perubahan pelaporan.
- Implikasi/aksi: investigasi penurunan tercatat; jangan hanya membaca capaian target dan jangan klaim tren tanpa validasi 2024.
- Chart terkait: M3.

### INS-017 — ASI eksklusif naik 13,59 poin persen (2019→2024)
- Status: validated
- Pertanyaan: Bagaimana tren ASI eksklusif?
- Data/indikator: `asi_eksklusif_pct`, 2018–2025, 27 wilayah.
- Metode: median per tahun; ulangi tanpa 4 nilai >100%.
- Hasil: median **66,77% → 80,36% → 87,55%** (2019/2024/2025); +13,59 pp 2019→2024; tanpa >100% 66,60→80,36; 2018 n=26 (1 nol).
- Uji ketahanan: arah naik konsisten; 4 nilai >100% tidak mengubah arah.
- Batasan: denominator tidak tersedia; 2018 low base; 4 nilai >100%.
- Implikasi/aksi: tren positif; validasi denominator sebelum klaim capaian.
- Chart terkait: B1.

### INS-018 — IMD dan ASI eksklusif berasosiasi positif setelah kontrol wilayah dan tahun
- Status: validated
- Pertanyaan: Apakah IMD berkaitan dengan ASI eksklusif?
- Data/indikator: `imd_pct` vs `asi_eksklusif_pct`, 2019–2025; 189 pasangan.
- Metode: Spearman pooled/within-region/two-way; ulangi tanpa >100%.
- Hasil: pooled **0,241**; within-region **0,252**; two-way **0,197** dengan 95% CI **[0,0049; 0,3556]**; tanpa >100% two-way **0,224** (n=185).
- Uji ketahanan: tiga pendekatan searah; CI bootstrap tidak mencakup 0 tetapi batas bawah mendekati 0; flag tidak membalik.
- Batasan: ekologis; kedua praktik dilaporkan; bukan sebab-akibat.
- Implikasi/aksi: wilayah IMD rendah cenderung ASI rendah; paket promosi menyusui digabung.
- Chart terkait: B2.

### INS-019 — Beban BBLR absolut terkonsentrasi di lima kabupaten
- Status: validated
- Pertanyaan: Berapa beban BBLR absolut dan di mana terkonsentrasi?
- Data/indikator: `mart.v_bblr_absolute` (BBLR% × bayi lahir), 2019–2023.
- Metode: median absolut per tahun; total dan top-5 2022; cek 2023 n=20.
- Hasil: median **707,4 (2019) → 664,3 (2022) → 564,1 (2023, n=20)**; total 2022 **20.078** bayi; top-5 **42,3%** (Sukabumi 1.925, Bogor 1.905, Garut 1.724, Bandung 1.637, Cianjur 1.297).
- Uji ketahanan: 2022 tahun terakhir n=26; 2023 tidak lengkap; pola top-5 stabil.
- Batasan: persen × bayi lahir; 2023 7 nol BBLR; denominator volatility.
- Implikasi/aksi: alokasi BBLR memakai jumlah, bukan hanya persen.
- Chart terkait: B4.

### INS-020 — Sanitasi layak naik 33,49 poin persen dan gap menyempit, tetapi 2025 adalah artefak ceiling
- Status: validated
- Pertanyaan: Bagaimana tren dan ketimpangan sanitasi layak?
- Data/indikator: `sanitasi_layak_pct`, 2014–2025, 27 wilayah.
- Metode: median, gap 100−x, perubahan absolut; CV mentah hanya diagnostik; cek nilai 2025.
- Hasil: median **62,29% → 95,78%** (2014→2024); **gap 100−x turun 37,71 → 4,22 pp**; CV mentah **0,344 → 0,167** hanya diagnostik, tidak ditafsirkan sebagai konvergensi karena ceiling; 2 nilai 2019 >100% (maks 173%); **2025 = 100,00% di 27/27 wilayah**.
- Uji ketahanan: tren 2014–2024 konsisten; gap absolut dan median searah; 2025 tidak dipakai karena ceiling.
- Batasan: definisi administratif; >100%; 2025 belum ber-flag.
- Implikasi/aksi: capaian membaik dan gap absolut menyempit; tandai 2025 tidak dapat dipakai sampai verifikasi.
- Chart terkait: S1, S9.

### INS-021 — Balita ditimbang turun 6,7% median per wilayah (2019→2023); 2024 turun tajam dan perlu verifikasi
- Status: validated
- Pertanyaan: Bagaimana tren cakupan penimbangan?
- Data/indikator: `balita_ditimbang_count`, 2019–2024, 27 wilayah.
- Metode: median per tahun; median perubahan per wilayah 2019→2023 dan 2019→2024; flag `bad_denominator` 2021; tanpa dua penyebut ekstrem.
- Hasil: **median tahunan 27 wilayah (bukan total)** **108.122 (2019) → 92.647 (2023) → 74.120 (2024)**; median perubahan per wilayah **−6,7% (2019→2023; 23/27 turun)** dan **−14,9% (2019→2024; 26/27 turun)**; total **3.175.075 → 2.636.149 (−17,0%)**; 2021/2022 n=25; dua penyebut 2021 (Kuningan 62, Cirebon 142) dikeluarkan.
- Uji ketahanan: arah turun konsisten setelah flag; rasio ditimbang/bayi lahir stabil 3,72→3,78 (2019→2023), sehingga penurunan 2019→2023 sejalan dengan penurunan kelahiran; 2024 turun tajam di luar pola itu.
- Batasan: proxy, **jumlah tercatat, bukan angka partisipasi**; tanpa populasi balita; 2024 kemungkinan pelaporan belum lengkap.
- Implikasi/aksi: pantau penimbangan, tetapi validasi 2024 sebelum dipakai sebagai tren; jangan klaim partisipasi.
- Chart terkait: L4.

### INS-022 — Tenaga gizi per 10.000 balita naik hampir dua kali, puskesmas relatif stabil
- Status: validated
- Pertanyaan: Apakah kapasitas tenaga/fasilitas meningkat?
- Data/indikator: `mart.v_capacity_ratios`, 2019–2024.
- Metode: median per tahun; bandingkan 2019→2024; cek flag denominator.
- Hasil: nakes gizi **6,73 → 13,35** (+98%); puskesmas **3,70 → 4,51**; bidan per 1.000 ibu hamil **29,42 → 46,24**; posyandu aktif per 10.000 **111,5 → 211,1** (2019 n=25).
- Uji ketahanan: arah naik konsisten; 2021/2022 n=24/25.
- Batasan: rasio memakai denominator penimbangan; jumlah bukan kualitas.
- Implikasi/aksi: kapasitas tenaga gizi meningkat; bukan bukti kecukupan.
- Chart terkait: L1.

### INS-023 — Prioritas WASH 2024: empat wilayah, dua konsisten dengan 2023
- Status: validated
- Pertanyaan: Wilayah mana yang perlu prioritas WASH?
- Data/indikator: `sanitasi_layak_pct` × `stunting_pct`, 2024; robustness 2023.
- Metode: kuadran tertile sanitasi terendah × stunting tertinggi; ulangi 2023.
- Hasil: 2024 — Garut 91,34%/11,67%, Kab. Tasikmalaya 75,62%/9,20%, Kota Bandung 69,46%/8,85%, Kota Tasikmalaya 34,56%/17,08%; 2023 juga memuat Kab. Tasikmalaya dan Kota Tasikmalaya.
- Uji ketahanan: dua wilayah stabil; dua wilayah bergeser; median split menghasilkan 7 wilayah karena distribusi skewed — gunakan tertile.
- Batasan: deskriptif bersama, bukan kausal; sensitif ambang.
- Implikasi/aksi: 4 wilayah prioritas 2024, 2 konsisten; validasi lapangan.
- Chart terkait: S5.

### INS-024 — Komplikasi per 100 ibu hamil konstan 20% by construction
- Status: rejected
- Pertanyaan: Berapa komplikasi per 100 ibu hamil?
- Data/indikator: `komplikasi_ibu_hamil_est` / `ibu_hamil_count`, 2019–2023.
- Hasil: median per 100 = **20,0%** setiap tahun 2019–2023; 2023 range 19,993–20,008 (8 nilai unik); 2020–2022 memiliki outlier 26–30% akibat penyebut.
- Alasan rejected: dataset adalah perkiraan 20% dari ibu hamil; median hampir konstan dan tidak ada variasi substantif yang bisa dianalisis (QG2/QG5/QG10 gagal).
- Chart terkait: M5.

### INS-025 — Persalinan fasyankes–BBLR tidak robust terhadap penanganan flag
- Status: rejected
- Pertanyaan: Apakah persalinan fasyankes berkaitan dengan BBLR?
- Data/indikator: `persalinan_fasyankes_pct` vs `bblr_pct`, 2021–2025.
- Hasil: two-way rho **−0,138** (n=127); tanpa >100% n=100, rho **−0,397**; p-value tidak ditampilkan.
- Alasan rejected: arah/ukuran berubah drastis saat nilai >100% dikeluarkan; tidak robust (QG2).
- Chart terkait: M6.

### INS-026 — Praktik bayi tidak menunjukkan asosiasi robust dengan stunting
- Status: rejected
- Pertanyaan: Apakah ASI/IMD/BBLR berkaitan dengan stunting?
- Data/indikator: `asi_eksklusif_pct`, `imd_pct`, `bblr_pct` vs `stunting_pct`, 2019–2025.
- Hasil: ASI two-way **−0,143**; IMD **+0,040**; BBLR **+0,030**; n=188/162/154; p-value tidak ditampilkan.
- Alasan rejected: tidak ada asosiasi yang konsisten dan cukup kuat; BBLR cross-section hilang setelah kontrol (INS-007); ASI lemah (INS-014).
- Chart terkait: B5.

### INS-027 — Sanitasi–diare tidak menunjukkan asosiasi robust
- Status: rejected
- Pertanyaan: Apakah sanitasi berkaitan dengan diare?
- Data/indikator: `sanitasi_layak_pct` vs `diare_per_1000`, 2019–2024; n=184.
- Hasil: pooled **−0,092**; within **−0,179**; two-way **+0,013**; p-value tidak ditampilkan.
- Alasan rejected: arah tidak konsisten setelah kontrol tahun; tidak bisa menjadi dasar jalur sanitasi→diare.
- Chart terkait: S4, S7.

### INS-028 — Posyandu aktif % dan nakes gizi tidak berkaitan robust dengan stunting
- Status: rejected
- Pertanyaan: Apakah kapasitas posyandu/nakes gizi berkaitan dengan stunting?
- Data/indikator: `mart.v_posyandu_active_pct`, `nakes_gizi_per_10000_balita` vs `stunting_pct`, 2019–2024.
- Hasil: posyandu two-way **−0,122** (n=160); nakes gizi **−0,004** (n=157); p-value tidak ditampilkan.
- Alasan rejected: tidak robust; indikator % aktif juga invalid (lihat INS-029).
- Chart terkait: L6.

### INS-029 — Persentase posyandu aktif tidak reliabel
- Status: rejected
- Pertanyaan: Apakah % posyandu aktif dapat dipakai sebagai indikator?
- Data/indikator: `mart.v_posyandu_active_pct`, 2019–2025.
- Hasil: 2019 Kab. Cirebon **50.966,67%** (1.529 aktif/3 total); 2020 **16/27** wilayah = 100%; 2024 **14/27** = 100%; 2025 median **15,53%** (5 wilayah 0% flagged).
- Alasan rejected: denominator `posyandu_count` tidak konsisten/ceiling; bukan sinyal kinerja (QG7/QG2).
- Chart terkait: L2 (kualitas, bukan Inti).

### INS-030 — Data sanitasi 2025 tidak dapat dipakai (ceiling 100%)
- Status: validated (kualitas)
- Pertanyaan: Apakah data sanitasi 2025 dapat dipakai?
- Data/indikator: `sanitasi_layak_pct`, 2025.
- Hasil: **27/27 wilayah = 100,00%** (min=max=100); 2 nilai 2019 >100% (maks 173%); 1 nol 2018/2019.
- Uji ketahanan: bukan pola bertahap; semua wilayah tepat 100% menunjukkan ceiling/artefak pelaporan.
- Batasan: belum ada flag `ceiling_100`.
- Implikasi/aksi: tandai 2025 tidak dapat dipakai; verifikasi sumber; tambah flag.
- Chart terkait: S9.

---

## 8. Revisi pasca-review (2026-12-13)

Syarat manusia sebelum UI, dan tindak lanjutnya:

1. **Penyebut rasio kapasitas. Selesai (ADR-012, disetujui sementara).** `balita_ditimbang_count` adalah cakupan, bukan populasi; turun 6,7% median per wilayah 2019→2023 dan 14,9% 2019→2024, sehingga rasio per 10.000 "balita" menggelembung. Uji: `ibu_hamil_count`/`bayi_lahir_count` median 1,08 (P10 0,96; P90 1,18) — **konsisten dengan angka sasaran**, bukan terbukti; `balita_ditimbang_count`/`bayi_lahir_count` stabil 3,72→3,78 (2019→2023). Rasio "per 1.000 bayi lahir" hanya untuk perbandingan antarwilayah satu tahun; tren kapasitas = jumlah absolut. L3 default 2023 memakai **27/27** (aturan median); uji 3× memakai 26/27. Label **"bayi lahir ≠ populasi balita"**.
2. **Indikator mendekati 100%. Selesai.** Sanitasi memakai gap `100 − x`; `mart.v_sanitasi_gap_pct` tersedia. Sanitasi 2025 **27/27 = 100,00%** sudah di-flag `ceiling_100` oleh `normalize.py` (config `ceiling_years`) dan di-backfill migrasi 0004; flag dianggap inti sehingga keluar dari tren/KPI.
3. **Statistik panel. Selesai.** Cluster bootstrap per wilayah 1.000 ulangan; rho + 95% CI + n + ukuran efek (lemah/sedang/kuat); p-value dihapus dari insight korelasi. EMPAT insight korelasi (INS-007/008/009/011) menjadi `candidate`; INS-006 tetap `validated` karena CI [0,2049; 0,5343] tidak mencakup 0. Hasil nihil ditulis **“tidak terdeteksi”**.
4. **S5.** Tetap **Inti** dengan label **"Prioritas WASH (deskriptif)"**; bukan bukti asosiasi/kausalitas. Bila label prioritas dianggap terlalu kuat, turunkan ke Konteks dan tambahkan satu Inti lain di halaman Sanitasi.
5. **Agregat n berbeda.** Tiap titik tren menampilkan `n`/`n_total`; korelasi panel memakai panel seimbang atau menampilkan jumlah wilayah per tahun. Jangan membandingkan median tahun dengan n berbeda tanpa penanda.
6. **Arah tren janggal.** Persalinan: median per wilayah -8,14 pp (2021→2024), 18/27 turun; 2023→2024 -7,64 pp, 16/27 turun; penurunan tersebar, tetapi 2024 perlu verifikasi pelaporan. Balita ditimbang: 2019→2023 median per wilayah -6,7% (23/27 turun), sejalan dengan penurunan kelahiran (rasio ditimbang/bayi lahir stabil). **2024: `bayi_lahir_count` tidak tersedia (0 baris); rasio 2024 tidak dapat dihitung.** Dengan penyebut 2023 (bukan tahun sama), median 3,51 vs 3,82 (2023); ditimbang 2024 vs 2023 median **-6,8%** (19/27 turun). Tandai 2024 di G2/G4/KPI sebagai **diduga undercount**; L4 memakai 2019–2023 untuk tren utama.
   - **Koreksi angka total:** total ditimbang **3.175.075 (2019) → 2.636.149 (2024) = -538.926 (-17,0%)**, bukan total. Angka 31,4% lama adalah selisih median-tahun (108.122→74.120), bukan total; median perubahan per wilayah **-14,9%** (26/27 turun). 2023→2024 total -8,1%.
   - **Kandidat anomali** (turun >30% vs median -14,9%): **Kab. Subang -40,7%; Kab. Purwakarta -36,2%; Kab. Bogor -34,8%; Kab. Indramayu -30,8%**. Kontributor absolut terbesar: **Kab. Bogor -153.658**. Penyebut kontribusi: **28,5% dari penurunan total bersih (-538.926)** atau **26,2% dari jumlah penurunan seluruh wilayah yang turun (-586.082)**. Wilayah yang **naik**: **Kab. Karawang +47.156 (+42,9%)**; ini menjelaskan selisih net vs sum negatif.

| Wilayah | Ditimbang 2019→2020→2021→2022→2023→2024 | Stunting_count 2019→2020→2021→2022→2023→2024 | Pola |
|---|---|---|---|
| Kab. Bogor | 442.162→344.637→280.218→325.557→340.739→288.504 | 18.752→34.020→30.844→18.666→**6.231**→7.722 | **Patah mendadak 2022→2023** pada count (−67%) saat ditimbang naik 4,7%; indikasi pelaporan, bukan cakupan. 2024 ditimbang turun 15,3%. |
| Kab. Subang | 112.385→83.007→101.272→89.202→**43.278**→66.682 | 2.476→4.283→2.088→1.188→1.667→1.392 | **Patah denominator 2022→2023** (−51,5%); count 2021→2022 turun lalu rebound. Rasio count/ditimbang berubah tajam; tafsirkan hati-hati. |
| Kab. Purwakarta | 71.441→45.843→55.740→64.799→66.520→**45.549** | 3.451→8.051→3.709→**1.438**→984→1.199 | **Patah count 2021→2022** (−61%) saat ditimbang **naik 16,3%** (bukan stabil); karena di luar ambang penyebut ±10%, tidak masuk `series_break`; 2024 denominator turun 31,5%. |
| Kab. Indramayu | 121.208→112.807→93.185→97.812→105.450→83.898 | 19.458→11.166→5.208→3.797→3.440→2.488 | **Bertahap** pada count; ditimbang turun bertahap lalu 2024 −20,4%. |

**Aturan tafsir:** jangan menulis “jumlah stunting turun X%” tanpa membandingkan dengan jumlah ditimbang pada tahun yang sama. Bogor 2023 adalah contoh count turun saat denominator naik (bukan efek cakupan); Subang 2023 adalah contoh denominator turun tajam yang dapat mengubah rate.
7. **Dashboard.** Keputusan final 2026-12-13: **G1, G2, G4, M1, B1, S1, L3** (7 chart). Status Gizi memakai pengecualian eksplisit **maks. 3**; tema lain maks. 2. **G3 tetap di Status Gizi**, **B2 tidak masuk Dashboard**, **L4 tetap di Layanan** dengan catatan **“jumlah tercatat, bukan cakupan”**. L3 memakai tahun terbaru `bayi_lahir_count` yang lengkap dan label **“bayi lahir ≠ populasi balita”**.
8. **Rasio kapasitas (ADR-012).** Disetujui sementara: rasio "per 1.000 bayi lahir" hanya untuk perbandingan antarwilayah pada satu tahun; tren kapasitas sebagai jumlah absolut. `bayi_lahir_count` lengkap 2019–2023; aturan median menandai **Tasikmalaya 2022** dan **Indramayu 2021**, sehingga 2023 default L3 = **27/27** (n=27). Label wajib: "bayi lahir ≠ populasi balita". Kesimpulan `ibu_hamil_count`/`bayi_lahir_count` ditulis **"konsisten dengan angka sasaran"**, bukan terbukti.
   - Deret `bayi_lahir_count` 2019–2023:

| Tahun | Kab. Tasikmalaya | Kab. Indramayu |
|---|---:|---:|
| 2019 | 28.788 | 33.271 |
| 2020 | 30.357 | 28.749 |
| 2021 | 29.183 | **6.769** (flag) |
| 2022 | **6.270** (flag) | 23.815 |
| 2023 | 26.472 | 24.520 |

   - Rasio lonjakan year-over-year ≥2×: **Kab. Tasikmalaya 2023** (6.270→26.472; **4,22×**) dan **Kab. Indramayu 2022** (6.769→23.815; **3,52×**). Uji kepekaan 3× (juga 2×/4×) mengeluarkan Tasikmalaya 2023; L3 menjadi 26 wilayah, prioritas tetap Kab. Bogor dan Kab. Bandung.
   - L3 default (median rule): p75 beban 5.514; p25 kapasitas 1,176/1.000 bayi lahir. L3 ambang 3×: p75 5.151; p25 1,169. Prioritas sama: **Kab. Bogor 6.231/0,94** dan **Kab. Bandung 13.321/1,01**.
9. **Data populasi BPS.** ADR terpisah diusulkan; cek lisensi sebelum impor.

### 8.1 Tindak lanjut review 2026-12-13 (banner survei, `series_break`, G8)

1. **Banner survei. Selesai di UI.** Dashboard dan Status Gizi menampilkan “Bukan prevalensi survei (SSGI/SKI)” dengan pembanding provinsi **SSGI 2021 24,5%**, **SSGI 2022 20,2%**, **SKI 2023 21,7%** (Kemenkes RI). Tidak ada KPI/teks yang menyatakan target nasional tercapai. G2 menyediakan toggle pembanding survei pada sumbu kanan; default mati karena skala dan metode berbeda.
2. **`series_break`. Selesai sebagai flag diagnostik.** Aturan: perubahan `stunting_pct` **≥50%** year-over-year saat `balita_ditimbang_count` bergerak **≤10%**; hanya tahun berurutan; nilai tidak dihapus. Flag berlaku pada tahun patahan + satu tahun sesudahnya; untuk perubahan 2019→2024, setiap patahan dalam periode ikut ditandai. Implementasi: `backend/app/ingestion/quality.py` (`classify_series_break`), `backend/app/db/queries.py` (`_series_break_events`, `_attach_series_breaks`), endpoint `/api/v1/analytics/series-breaks`. UI juga menghitung aturan yang sama dari observasi mentah agar preview lama tetap menampilkan penanda.
3. **Hasil 2019–2024 (produksi): 12 peristiwa di 9 wilayah; 20 wilayah-tahun ditandai (termasuk tahun setelah patahan).**
   - 2020: Kab. Bandung (+115,4%), Kab. Bandung Barat (+78,6%), Kota Tasikmalaya (+60,5%).
   - 2022: Kab. Garut (+216,1%), Kota Bogor (−55,6%), Kota Bekasi (−56,3%).
   - 2023: **Kab. Bogor (−66,7%)**, Kab. Bandung Barat (−52,6%).
   - 2024: Kab. Bandung (+55,3%), Kota Sukabumi (+90,6%), Kota Cimahi (−70,7%), Kota Tasikmalaya (+110,6%).
   - **Purwakarta 2022 tidak masuk flag** karena penyebut naik 16,3%, di luar ambang ±10%; teks lama “ditimbang relatif stabil” dikoreksi.
4. **Perlakuan judul.** G1/G4 memilih tertinggi/terbesar dari wilayah **tanpa** `series_break` pada tahun itu dan menampilkan jumlah wilayah ber-patahan yang tetap ada di chart/tabel. G3 menghitung judul dari 18 wilayah tanpa patahan: **15 membaik, 3 memburuk, 9 dikecualikan**. Wilayah ber-patahan tetap tampil dengan garis putus-putus dan badge “Patahan …”. G5 menandai sel dengan ⚠.
5. **L3.** Chart L3 belum dibangun di UI (tahap Layanan). Data/flag sudah tersedia; saat chart dibuat wajib memakai `series_break` dan menandai **Kab. Bogor 6.231 = angka sesudah patahan 2022→2023**, bukan penurunan nyata atau bukti kinerja.
6. **G8 diturunkan ke Konteks.** Pertanyaan diubah menjadi wilayah yang menyimpang dari pola underweight–stunting (regresi OLS + |z residual| ≥1,5). 2024: Garut (+2,34) dan Kota Tasikmalaya (+2,30) di atas pola; Kota Banjar (−1,74) dan Kota Cimahi (−1,55) di bawah pola. Label “determinan” dihapus; panel rho 0,368/CI 0,205–0,534 tetap dilaporkan sebagai konteks.
7. **Karawang.** Anomali berlawanan arah **+47.156 (+42,9%)** dicatat di Metodologi: kemungkinan perluasan cakupan, bukan perbaikan prevalensi; bobot tetap 2019 melindungi tren berbobot.
8. **Urutan merge.** PR #1 harus di-merge dengan **rebase/merge commit (bukan squash)** setelah preview disetujui; PR #2 kemudian diarahkan ke `main` dan CI dijalankan ulang. Jangan merge sebelum persetujuan manusia.

## 9. Status setelah 2b

2b sudah dijalankan di branch `phase3b-2b`:
- migrasi `0004_phase3b_catalog.sql` (grup, `ceiling_100`, registri 13 indikator turunan, view gap & kapasitas per 1.000 bayi lahir);
- `normalize.py` menandai `ceiling_100` untuk tahun yang dikonfigurasi (`config/datasets.yaml`);
- endpoint generik melayani indikator turunan + `/meta/derived`;
- bootstrap per wilayah 1.000 ulangan; p-value dihapus dari insight korelasi; 4 insight korelasi menjadi `candidate`;
- tes paritas YAML↔`meta.dataset`;
- backup `meta`/`core`/`mart` + uji migrasi di DB dev sebelum produksi.

Berikutnya: **2c UI** (rute 7 halaman, filter URL, komponen, Dashboard final, Metodologi). Setiap halaman tema wajib memuat kotak **“Hubungan diuji, tidak terdeteksi”** berisi n, periode, dan batasan (INS-007/008/009/011/014); label efek INS-006 mencantumkan lebar CI (“sedang; CI lebar 0,33”).

**2c-1 fondasi (2026-12-13, branch `phase3b-2c-1`, belum merge):** rute `/status-gizi`, `/ibu-hamil-persalinan`, `/bayi-asi`, `/sanitasi-infeksi`, `/layanan-pemantauan`; Dashboard/Metodologi tetap; nav baru + tautan halaman lama di footer; filter URL `?tahun=&wilayah=`; komponen `InsightChart`, `TrendBand`, `ChangeDumbbell`, `IndicatorMapRank`, `NullFindingsBox`; placeholder halaman tema. Verifikasi: backend 59 passed/1 skipped; frontend build sukses; Playwright 16 passed. Preview Vercel harus disetujui sebelum merge.
