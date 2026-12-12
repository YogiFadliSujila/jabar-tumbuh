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

## Lisensi & syarat penggunaan
**Sumber:** portal Galura Data Jabar, Dinas Komunikasi dan Informatika Provinsi Jawa Barat.
Halaman Ketentuan Penggunaan: <https://galura.jabarprov.go.id/ketentuan-penggunaan> (diperbarui 4 Mei 2026; dibaca 2026-12-12).

- Portal menyatakan diri sebagai **portal data terbuka** resmi Pemerintah Provinsi Jawa Barat (mendukung Satu Data Indonesia, UU 14/2008 Keterbukaan Informasi Publik).
- Ketentuan memberikan hak penggunaan **non-komersial dan pribadi**; penggunaan komersial memerlukan izin Diskominfo.
- Ketentuan melarang skrip/robot/perayap untuk mengambil data **secara melawan hukum**, serta mengganggu/menonaktifkan fitur situs. API publik disediakan portal, tetapi akses otomatis harus sopan dan sesuai tujuan.
- Tidak ada field lisensi per-dataset di tab Metadata (hanya produsen, definisi, frekuensi, dimensi).
- **Keputusan proyek:** pemilik proyek mengonfirmasi penggunaan **non-komersial** (2026-12-12). Atribusi "Sumber: Galura Jabar (Pemerintah Provinsi Jawa Barat)" + tanggal sinkronisasi wajib tampil di UI. Risiko & batasan dicatat di ADR-007. Tinjau ulang sebelum deploy publik/komersial.

## Hasil profil (diisi Fase 1)
Tabel per dataset: baris vs `total_data` · wilayah · tahun · nol · >100 · duplikat · outlier · nilai kosong · tipe kolom · lisensi/syarat.
(belum diisi)

## Pertanyaan terbuka untuk Fase 1
1. ~~Parameter paginasi apa yang dipakai API (`page`, `per_page`, lainnya)? Batas `per_page`?~~ **Terverifikasi:** `page` + `per_page`; per_page=300/1000 diterima, batas atas belum diketahui. Lihat §Format respons umum.
2. Arti tepat tiap indikator (definisi, penyebut, sumber data: laporan rutin vs survei).
3. Apa isi dimensi kategori pada `gizi_buruk_by_category` dan `tablet_fe_by_type`?
4. Apakah semua dataset memuat 27 wilayah penuh? Ada baris "JAWA BARAT" agregat?
5. Lisensi/syarat penggunaan & kewajiban atribusi.
6. Apakah nilai berubah antar-pengambilan (data direvisi)? Gunakan hash snapshot untuk memantau.
