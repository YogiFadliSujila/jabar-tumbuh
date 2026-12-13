# 02 — Katalog Data

Sumber: portal Galura Jabar (Pemerintah Provinsi Jawa Barat). Manifest mesin-baca: `config/datasets.yaml`.

## Fakta terverifikasi (dicek langsung ke API oleh penyusun template)
Hanya **2 dari 22** API yang diperiksa: `stunting_pct` dan `anc_visit_pct`. Sisanya wajib diperiksa di Fase 1.

**Format respons umum**
- Amplop: `{code, message, data[], error, pagination{page, per_page, total_page, total_data, has_next, has_previous}, source{rows, cols}, metadata[], metadata_filter[]}`.
- `per_page` default = 100. **Paginasi terverifikasi 2026-12-12:** parameter query `page` dan `per_page` (bukan `limit`/`offset`).
  - `?page=2` → `page=2`, baris pertama `id=101`; `?per_page=5` → 5 baris, `total_page=60`.
  - `?per_page=300` → 297 baris, `total_page=1`; `?per_page=1000` juga 297 baris (belum ada bukti batas atas).
  - `?page=99` → 0 baris, `code=200`; `?page=0` → validation error; `?per_page=0` → HTTP 500.
- **Akses:** API berada di balik Cloudflare. `httpx`/`curl` tanpa fingerprint browser → **403** challenge; `curl_cffi` dengan impersonasi Chrome → **200**. Keputusan & risiko ada di `agent/DECISIONS.md` ADR-006/007.
- `metadata_filter` memuat daftar nilai unik (kode wilayah, tahun, kategori) → berguna untuk validasi.
- **Nilai numerik berupa string** (`"9.04"`) → wajib dikonversi.
- Wilayah: 27 kab/kota (kode 3201–3218 kabupaten; 3271–3279 kota), provinsi 32.

**`stunting_pct`** — kolom `persentase_balita_stunting`; tahun 2014–2024; 27 × 11 = 297 baris.
- **Metadata resmi halaman dataset (dibaca 2026-12-12):** "Nilai 0 pada dataset ini menjelaskan bahwa data tidak tersedia" — hasil desk kab/kota yang disepakati program Provinsi. Ini mengonfirmasi makna `suspect_zero`, bukan stunting 0%.
- Definisi resmi: kondisi anak dengan tinggi badan lebih rendah dari standar usianya akibat kekurangan gizi kronis yang berlangsung lama.
- Nilai berayun tajam antartahun di beberapa wilayah (contoh: Kab. Bandung 17,14 → 8,34 → 7,52 untuk 2014–2016; Kab. Sumedang 0 → 15,27 untuk 2014→2015). Pola ini lebih mirip **data administratif** (laporan layanan) daripada prevalensi survei. *Hipotesis — verifikasi definisi/metodologi di halaman dataset.* Jangan membandingkan langsung dengan angka survei nasional tanpa catatan.

**`anc_visit_pct`** — format *long* dengan kolom kategori `jenis_kunjungan` (K1, K4, K6); kolom `persentase_kunjungan`; tahun 2019–2025.
- Ada nilai **> 100 %** (mis. 132,6; 138,3) → sasaran (penyebut) berupa estimasi. Flag `over_100`; jangan dipotong diam-diam.
- K6 tercantum di filter tetapi tidak muncul di halaman pertama (2019–2020) → kemungkinan hanya tersedia pada tahun tertentu.

**Implikasi:** rentang tahun **berbeda antar dataset** → analisis lintas-dataset memakai irisan tahun; tampilkan ketersediaan per indikator.

## Masalah pada file daftar asli (sudah dirapikan di manifest)
- Baris 2 memiliki sel tambahan (URL API kategori gizi buruk salin-tempel) → diabaikan; API yang benar = kolom API pada barisnya.
- Beberapa URL berakhir `…jawa-barat|` tanpa spasi sebelum `|` → saat mem-parsing, buang `|` dan spasi.
- Baris 18 vs 21 (posyandu **aktif** vs posyandu) dan baris 10/12 (persen vs jumlah ASI) berpotensi tumpang-tindih → perlakukan sebagai pasangan (lihat relasi).

## Kelompok & peran
| Kelompok | Dataset (key) | Peran |
|---|---|---|
| Outcome gizi balita | stunting_pct, stunting_count, gizi_buruk_by_category, underweight_bbu_count | outcome |
| Ibu hamil | ibu_hamil_count (denominator), persalinan_fasyankes_pct, tablet_fe_by_type, anc_visit_pct, komplikasi_ibu_hamil_est | layanan / risiko |
| Bayi | asi_eksklusif_pct, asi_eksklusif_count, bblr_pct, imd_pct, bayi_lahir_count (denominator) | determinan |
| Lingkungan | diare_balita_count, sanitasi_layak_pct | determinan |
| Kapasitas | puskesmas_count, posyandu_count, posyandu_aktif_count, bidan_count, nakes_gizi_count | kapasitas |
| Penyebut | balita_ditimbang_count, ibu_hamil_count, bayi_lahir_count | denominator |

## Denominator & indikator turunan (rencana)
| Turunan | Rumus | Catatan |
|---|---|---|
| Stunting hitung-ulang (%) | `stunting_count / balita_ditimbang_count × 100` | bandingkan dengan `stunting_pct` → uji konsistensi |
| Gizi buruk per 1.000 balita ditimbang | `gizi_buruk / balita_ditimbang × 1000` | per kategori |
| Kurang gizi BB/U (%) | `underweight_bbu_count / balita_ditimbang × 100` | bukan stunting |
| Diare per 1.000 balita ditimbang | `diare_balita_count / balita_ditimbang × 1000` | proxy; "ditimbang" ≠ populasi |
| BBLR absolut | `bblr_pct × bayi_lahir_count / 100` | beban absolut |
| Cakupan tablet Fe (%) | `tablet_fe / ibu_hamil_count × 100` | per jenis tablet; bisa >100 |
| Komplikasi per 100 ibu hamil | `komplikasi_est / ibu_hamil_count × 100` | angka perkiraan |
| % posyandu aktif | `posyandu_aktif / posyandu × 100` | |
| Rasio kapasitas | puskesmas, posyandu aktif per 10.000 balita ditimbang; bidan per 1.000 ibu hamil; tenaga gizi per 10.000 balita ditimbang | |
| Kebocoran layanan | `K1 − K4`, `K4 − K6` (poin persen) | hanya bila penyebut konsisten |
| ASI konsistensi | `asi_eksklusif_count` vs `asi_eksklusif_pct` | cek arah/tingkat |

> **Peringatan penyebut:** `balita_ditimbang_count` adalah partisipasi penimbangan, **bukan** populasi balita. Selalu beri catatan. Bila ada sumber populasi resmi lain, usulkan lewat `DECISIONS.md` (jangan ditambahkan diam-diam).

### Aturan flag penyebut (2026-12-12)
Berlaku untuk `balita_ditimbang_count`, `ibu_hamil_count`, `bayi_lahir_count` (ADR-010):
- `bad_denominator`: nilai hilang/non-positif, <1% median wilayah, atau <1.000 untuk balita ditimbang. Baris dipertahankan, tidak dihapus.
- `denominator_volatility`: nilai **<0,30× atau >4× median wilayah sendiri** (bukan perbandingan tahun-ke-tahun). Flag menandai **tahun yang menyimpang**; tahun pemulihan berikutnya tidak otomatis ter-flag. Ini sinyal review, bukan vonis error.
- Kedua flag dipropagasikan ke **semua indikator turunan** yang memakai penyebut tersebut: stunting hitung-ulang, gizi buruk/underweight/diare per penyebut, cakupan Fe, komplikasi per ibu hamil, BBLR absolut, rasio kapasitas. Baris turunan ber-flag tidak masuk analitik default.

### Flag diagnostik `series_break` (2026-12-13)
`series_break` menandai perubahan tajam `stunting_pct` (**≥50%** year-over-year) ketika `balita_ditimbang_count` bergerak **≤10%**. Flag hanya memakai tahun berurutan, menandai tahun patahan dan satu tahun sesudahnya, dan **tidak** menghapus nilai. Untuk perubahan periode (mis. 2019→2024), setiap patahan di dalam periode ikut ditandai. Flag dihitung saat baca (`backend/app/db/queries.py`) dan tersedia di `/api/v1/analytics/series-breaks`; tidak disimpan ke `core.observation.flags` agar tidak perlu re-ingest. Hasil produksi 2019–2024: **12 peristiwa di 9 wilayah**. Contoh: Kab. Bogor 2023 (4,78→1,59; denominator +4,7%) dan Kota Cimahi 2024 (9,42→2,76; denominator −4,6%). Purwakarta 2022 **tidak** masuk flag karena denominator +16,3% (di luar ±10%). Nilai tetap ditampilkan dengan badge; wilayah ber-patahan tidak dipakai untuk judul “terbaik/terburuk”.

### Flag `ceiling_100` (2026-12-13)
`sanitasi_layak_pct` 2025 bernilai tepat **100,00% di 27/27 wilayah** (min=max). Ini bukan capaian bertahap, melainkan artefak ceiling/pelaporan. Normalizer menandai `ceiling_100` untuk tahun yang tercantum di `config/datasets.yaml` (`ceiling_years`) **dan** untuk deteksi otomatis: bila ≥90% baris dalam satu tahun (minimal 20 wilayah) bernilai tepat 100, baris 100 diberi flag dan sinkronisasi mencatat warning. Migrasi `0004` mem-backfill baris yang sudah ada. Flag ini dianggap flag inti: dikeluarkan dari tren/KPI, tidak dipotong dari database.

Kenaikan median sanitasi terbesar terjadi **2020→2021 (+6,39 pp)**, lalu melambat (2021→2022 +2,30; 2023→2024 +1,16). Ini pola data administratif; bisa mencerminkan perubahan definisi/pelaporan, bukan hanya pembangunan. Jangan membaca 2019→2021 sebagai bukti kausal.

Hasil audit (`scripts/audit_denominators.py`, `notebooks/denominator_audit.md`):
| Dataset | bad_denominator | denominator_volatility | Temuan |
|---|---:|---:|---|
| balita_ditimbang_count | 2 | 2 | Kuningan 62 & Cirebon 142 (2021); hanya tahun 2021 yang volatile |
| ibu_hamil_count | 0 | 0 | tidak ada anomali dengan aturan ini |
| bayi_lahir_count | 0 | 2 | Tasikmalaya **2022** (6.270; 0,22× median 28.788); Indramayu **2021** (6.769; 0,28× median 24.520) |

**Implikasi untuk L3 (2023):** dengan aturan median, yang ber-flag adalah **Tasikmalaya 2022** (6.270; 0,22× median 28.788) dan **Indramayu 2021** (6.769; 0,28× median 24.520). Tahun 2023 **tidak** ber-flag, sehingga L3 default memakai **27 dari 27 wilayah**; nilai 2023 tetap ditandai sebagai tahun pemulihan dalam catatan. **Kab. Bogor 2023 (6.231) adalah angka sesudah patahan `series_break` 2022→2023; tandai di L3 dan jangan membacanya sebagai penurunan nyata.** Jangan mengisi nilai yang ber-flag dengan nol. Rasio “per 1.000 bayi lahir” hanya untuk perbandingan antarwilayah satu tahun, bukan tren; label “bayi lahir ≠ populasi balita”.

Deret 2019–2023:

| Tahun | Kab. Tasikmalaya | Kab. Indramayu |
|---|---:|---:|
| 2019 | 28.788 | 33.271 |
| 2020 | 30.357 | 28.749 |
| 2021 | 29.183 | **6.769** (flag) |
| 2022 | **6.270** (flag) | 23.815 |
| 2023 | 26.472 | 24.520 |

Daftar lonjakan year-over-year `bayi_lahir_count` ≥2×: **Kab. Tasikmalaya 2023** (6.270→26.472; 4,22×) dan **Kab. Indramayu 2022** (6.769→23.815; 3,52×). Uji kepekaan L3 2023 pada ambang 3× (dan 2×/4×) mengeluarkan Tasikmalaya saja; hasil kuadran **26 wilayah**, dengan prioritas Kab. Bogor dan Kab. Bandung. Default berbasis median tetap **27 wilayah**. Rincian di `docs/11` §8.

### Uji konsistensi stunting (2026-12-12)Rumus: `stunting_count / balita_ditimbang_count × 100` vs `stunting_pct` pada wilayah+tahun yang sama. Skrip: `scripts/check_stunting_consistency.py`; laporan: `notebooks/consistency_stunting.md`.

- 162 pasangan tersedia untuk irisan **2019–2024**; 2 pasangan dikecualikan karena penyebut tidak masuk akal: **Kuningan 2021 = 62** dan **Cirebon 2021 = 142** balita ditimbang (nilai lain minimal 6.615). Nilai ini wajib ber-flag kualitas.
- n=160: median resmi **6,42%**, median hitung-ulang **7,05%**, selisih median **−0,44 pp**, MAE **1,15 pp**, P90 |selisih| **3,05 pp**, maks |selisih| **10,58 pp**; Pearson **r=0,941**; 137/160 (85,6%) dalam ±2 pp. **23 wilayah-tahun** memiliki |selisih| > 2 pp; daftar lengkap di `notebooks/consistency_stunting.md`.
- Rasio median penyebut implisit/aktual **1,094** → `balita_ditimbang_count` mendekati, tetapi bukan identik dengan penyebut yang dipakai angka resmi.
- Tahun 2020 paling menyimpang (selisih median −1,94 pp; 13/27 dalam ±2 pp). Jangan mengaitkan dengan pandemi tanpa bukti.
- **Keputusan analitik:** chart outcome memakai `stunting_pct` resmi; hitung-ulang hanya alat uji kualitas. Jangan mengganti angka resmi dengan hitung-ulang.

## Lisensi & syarat penggunaan
**Sumber:** portal Galura Data Jabar, Dinas Komunikasi dan Informatika Provinsi Jawa Barat.
Halaman Ketentuan Penggunaan: <https://galura.jabarprov.go.id/ketentuan-penggunaan> (diperbarui 4 Mei 2026; dibaca 2026-12-12).

- Portal menyatakan diri sebagai **portal data terbuka** resmi Pemerintah Provinsi Jawa Barat (mendukung Satu Data Indonesia, UU 14/2008 Keterbukaan Informasi Publik).
- Ketentuan memberikan hak penggunaan **non-komersial dan pribadi**; penggunaan komersial memerlukan izin Diskominfo.
- Ketentuan melarang skrip/robot/perayap untuk mengambil data **secara melawan hukum**, serta mengganggu/menonaktifkan fitur situs. API publik disediakan portal, tetapi akses otomatis harus sopan dan sesuai tujuan.
- Tidak ada field lisensi per-dataset di tab Metadata maupun endpoint `/api/datasets/{slug}`. Metadata 22 dataset (ditarik 2026-12-12): **semua `klasifikasi=public`, `validate=approve`, `data_score_status=sangat_baik`**, produsen **DINAS KESEHATAN**; tidak ada field `license`. Tabel bukti: `notebooks/dataset_metadata.md` / `.json`; skrip: `scripts/fetch_dataset_metadata.py`. `klasifikasi=public` bukan lisensi terbuka — Ketentuan Penggunaan portal tetap berlaku.
- **Keputusan proyek:** pemilik proyek mengonfirmasi penggunaan **non-komersial** (2026-12-12). Atribusi "Sumber: Galura Jabar (Pemerintah Provinsi Jawa Barat)" + tanggal sinkronisasi wajib tampil di UI. Risiko & batasan dicatat di ADR-007. Tinjau ulang sebelum deploy publik/komersial.
- **Fitur unduh CSV ditahan** sampai ketentuan penggunaan diperiksa manusia (syarat STOP & REVIEW 1 nomor 8). Tidak ada endpoint/unduhan CSV di API atau UI sampai izin/klarifikasi.

## Hasil profil (Fase 1, 2026-12-12)
Sumber snapshot: API Galura, diunduh 2026-12-12 (lihat `data/raw/_manifest.json`, tidak di-commit). Total **22 dataset, 6.053 baris**. Laporan rinci + contoh nilai: `notebooks/profile_datasets.md`; ringkasan mesin: `notebooks/profile_datasets.json`; skrip: `scripts/profile_datasets.py`; matriks ketersediaan indikator × tahun: `notebooks/availability_matrix.md`. Fixture kecil (maks 30 baris/dataset, termasuk contoh kualitas) ada di `backend/tests/fixtures/`.

| Dataset | Baris | Tahun | Kategori | Field nilai | Nol | >100% | Outlier IQR | Grid |
|---|---:|---|---|---|---:|---:|---:|---:|
| stunting_pct | 297 | 2014–2024 | — | persentase_balita_stunting | 2 | 0 | 8 | 100% |
| stunting_count | 324 | 2014–2025 | — | jumlah_balita_stunting | 2 | — | 19 | 100% |
| gizi_buruk_by_category | 486 | 2019–2024 | kategori_gizi_buruk | jumlah_balita | 0 | — | 36 | 100% |
| underweight_bbu_count | 189 | 2019–2025 | — | jumlah_balita | 0 | — | 13 | 100% |
| ibu_hamil_count | 270 | 2016–2025 | — | jumlah_ibu_hamil | 0 | — | 11 | 100% |
| persalinan_fasyankes_pct | 135 | 2021–2025 | — | persentase_ibu_bersalin_di_fasyankes | 0 | 27 | 6 | 100% |
| tablet_fe_by_type | 869 | 2005–2023 | jenis_tablet | jumlah_bumil | 1 | — | 32 | 84,7% |
| anc_visit_pct | 459 | 2019–2025 | jenis_kunjungan | persentase_kunjungan | 0 | 139 | 26 | 81,0% |
| komplikasi_ibu_hamil_est | 135 | 2019–2023 | — | jumlah_perkiraan_bumil | 0 | — | 6 | 100% |
| asi_eksklusif_pct | 216 | 2018–2025 | — | persentase_pemberian_asi | 1 | 4 | 11 | 100% |
| bblr_pct | 189 | 2019–2025 | — | persentase_bblr | 8 | 0 | 1 | 100% |
| asi_eksklusif_count | 189 | 2019–2025 | — | jumlah_bayi | 0 | — | 8 | 100% |
| bayi_lahir_count | 135 | 2019–2023 | — | jumlah_bayi | 0 | — | 6 | 100% |
| imd_pct | 189 | 2019–2025 | — | persentase_imd | 0 | 1 | 10 | 100% |
| diare_balita_count | 189 | 2019–2025 | — | jumlah_kasus | 0 | — | 14 | 100% |
| sanitasi_layak_pct | 324 | 2014–2025 | — | persentase_sanitasi_layak | 2 | 2 | 15 | 100% |
| puskesmas_count | 270 | 2016–2025 | — | jumlah_puskesmas | 0 | — | 10 | 100% |
| posyandu_aktif_count | 189 | 2019–2025 | — | jumlah_posyandu_aktif | 7 | — | 8 | 100% |
| bidan_count | 270 | 2016–2025 | — | jumlah_bidan | 0 | — | 4 | 100% |
| nakes_gizi_count | 270 | 2016–2025 | — | jumlah_nakes_gizi | 4 | — | 13 | 100% |
| posyandu_count | 270 | 2016–2025 | — | jumlah_posyandu | 0 | — | 10 | 100% |
| balita_ditimbang_count | 189 | 2019–2025 | — | jumlah_balita | 0 | — | 8 | 100% |

Catatan metode: nilai string dikonversi ke angka (termasuk desimal koma); outlier = di luar 1,5×IQR per grup tahun+kategori; grid = 27 wilayah × tahun × kategori. Tidak ada nilai kosong, negatif, atau duplikat kunci (wilayah, tahun, kategori) setelah normalisasi. Outlier pada dataset hitungan sebagian besar adalah wilayah berpopulasi besar (Bogor/Bandung), bukan otomatis kesalahan.

### Masalah kualitas data (prioritas)
1. **Nol berarti tidak tersedia, bukan nol sebenarnya.** Metadata resmi `stunting_pct`: "Nilai 0 ... menjelaskan bahwa data tidak tersedia." Ditemukan 2 nol (Sumedang & Indramayu 2014) dan 2 nol di `stunting_count`. Nol lain: `bblr_pct` 8 (mayoritas 2023), `posyandu_aktif_count` 7 (2019 & 2025), `nakes_gizi_count` 4, `asi_eksklusif_pct` 1, `sanitasi_layak_pct` 2, `tablet_fe_by_type` 1. Jangan diperlakukan sebagai angka 0 pada chart; beri flag `suspect_zero`.
2. **Persentase >100% — dibedakan target-estimasi vs invalid.** `anc_visit_pct` 139/459 (maks 189,9), `persalinan_fasyankes_pct` 27/135 (maks 142,7), `asi_eksklusif_pct` 4/216, `sanitasi_layak_pct` 2/324, `imd_pct` 1/189. Dengan aturan ADR-009 (`100 < v ≤ 200` = `over_100_target_estimate`; `v > 200` = `over_100_invalid`), **semua nilai saat ini masuk target-estimasi; tidak ada yang invalid**. Sebaran bucket 100–110 / 110–125 / 125–150 / 150–200 / >200: persalinan 21/4/2/0/0; ANC 107/16/14/2/0; ASI 1/1/1/1/0; IMD 0/1/0/0/0; sanitasi 0/0/0/2/0. Jangan dipotong; flag + catatan penyebut estimasi wajib tampil. Ambang 200 adalah aturan screening, bukan definisi klinis.
3. **Desimal koma & format ribuan.** 80 nilai `anc_visit_pct` dan 24 nilai `sanitasi_layak_pct` memakai format `101,53`. Normalizer wajib menangani koma sebagai desimal; jika tidak, 104 baris hilang dari analisis. Untuk count, 4 nilai `underweight_bbu_count` terserialisasi sebagai float ribuan (`14.962`, `5.964`, `5.845`, `8.001`) → dikali 1000 dan diberi flag `number_format_repaired` (ADR-011); nilai mentah di profil masih 14,962.
4. **Kategori tidak lengkap / tidak seimbang.**
   - `anc_visit_pct`: K1 tersedia 2019–2025, K4 2019–2024, K6 hanya 2022–2025. Cascade K1→K4→K6 hanya lengkap untuk **2022–2024**.
   - `tablet_fe_by_type`: FE1 hanya 2005–2018, FE3 2005–2023; perbandingan FE1 vs FE3 hanya 2005–2018. Tahun 2005–2012 hanya memuat 25–26 dari 27 wilayah.
   - `gizi_buruk_by_category`: 3 kategori lengkap 2019–2024.
5. **Metadata satuan tidak konsisten.** `persalinan_fasyankes_pct` memiliki `satuan=ORANG` di API meski nilainya persen (58,24–142,70). Gunakan `unit` dari manifest, bukan kolom `satuan` mentah, dan tampilkan catatan kualitas.
6. **Rentang tahun berbeda.** Terpendek 2019–2023 (`komplikasi`, `bayi_lahir_count`), terpanjang 2005–2023 (`tablet_fe`) dan 2014–2025 (`stunting_count`, `sanitasi`). Analisis lintas-dataset memakai irisan tahun; `stunting_count` 2025 tidak punya pasangan `stunting_pct` (berakhir 2024).
7. **Outlier ukuran wilayah.** Hitungan mentah (Bogor, Bandung, dll.) wajar lebih besar; normalisasi dengan penyebut sebelum membandingkan. Outlier IQR di sini adalah sinyal untuk diperiksa, bukan bukti kesalahan.

Implikasi teknis: flag kualitas (`suspect_zero`, `over_100_*`, `bad_denominator`, `denominator_volatility`, `ceiling_100`, `outlier`) disimpan di `core.observation.flags`; nilai asli tetap disimpan; analitik default mengecualikan baris ber-flag inti kecuali dinyatakan lain (`include_flagged`).

## Pertanyaan terbuka untuk Fase 1
1. ~~Parameter paginasi apa yang dipakai API (`page`, `per_page`, lainnya)? Batas `per_page`?~~ **Terverifikasi:** `page` + `per_page`; per_page=300/1000 diterima, batas atas belum diketahui. Lihat §Format respons umum.
2. Arti tepat tiap indikator (definisi, penyebut, sumber data: laporan rutin vs survei). **Sebagian:** definisi stunting terverifikasi dari halaman dataset; dataset lain baru judul/metadata. Perlu dibaca sebelum analitik.
3. ~~Apa isi dimensi kategori pada `gizi_buruk_by_category` dan `tablet_fe_by_type`?~~ **Terverifikasi:** `kategori_gizi_buruk` (3 kategori) dan `jenis_tablet` (FE1/FE3); ANC memakai `jenis_kunjungan` (K1/K4/K6).
4. ~~Apakah semua dataset memuat 27 wilayah penuh? Ada baris "JAWA BARAT" agregat?~~ **Terverifikasi:** semua 27 kab/kota; tidak ada baris agregat provinsi. `tablet_fe` 2005–2012 hanya 25–26 wilayah.
5. ~~Lisensi/syarat penggunaan & kewajiban atribusi.~~ **Terverifikasi:** lihat §Lisensi & syarat penggunaan; non-komersial, atribusi wajib, tanpa lisensi per-dataset.
6. Apakah nilai berubah antar-pengambilan (data direvisi)? Gunakan hash snapshot untuk memantau; baru satu pengambilan (2026-12-12), jadi belum ada bukti revisi.
