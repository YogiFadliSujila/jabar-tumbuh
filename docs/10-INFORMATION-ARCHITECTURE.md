# 10 — Arsitektur Informasi: Dashboard + 5 Halaman Tema + Metodologi

Dokumen ini **menggantikan bagian "Halaman" di `docs/07-FRONTEND-GUIDE.md`** (agent: perbarui 07 agar merujuk ke sini). Pembagian tema mengikuti daftar dataset pemilik proyek (`docs/sources/daftar-dataset-stunting-gizi-261212.md`).

## 1. Peta halaman

| Rute | Halaman | Dataset utama | Peran |
|---|---|---|---|
| `/` | **Dashboard** | semua (dipromosikan dari halaman tema) | chart inti + kartu insight |
| `/status-gizi` | Status Gizi | #1–#4 (penyebut: #22) | luaran |
| `/ibu-hamil-persalinan` | Ibu Hamil dan Persalinan | #5–#9 | layanan & risiko maternal |
| `/bayi-asi` | Bayi dan Pemberian ASI | #10–#14 | praktik bayi |
| `/sanitasi-infeksi` | Sanitasi dan Infeksi | #15–#16 | lingkungan |
| `/layanan-pemantauan` | Layanan dan Pemantauan | #17–#22 | kapasitas & penimbangan |
| `/metodologi` | Metodologi & Kualitas Data | semua | sumber, definisi, flag, keterbatasan, ToS/atribusi |

Halaman ke-7 (Metodologi) tetap ada karena penjelasan flag (0 = tidak tersedia, >100 %, penyebut janggal) harus punya rumah. Boleh ditaruh di footer/menu sekunder.

Filter global di URL: `?tahun=&wilayah=`. Navigasi tetap di semua halaman. Setiap halaman diberi *lazy-load* per rute. Rute tema baru berada di balik `VITE_ENABLE_THEME_ROUTES`: **true di Preview**, **false di Production** sampai halaman disetujui; rute lama tetap hidup sebagai fallback.

## 2. Tiga tingkat chart (menjaga kualitas walau jumlahnya banyak)
- **Inti** — didukung insight `validated` (`INS-xxx`). Judul = kalimat temuan.
- **Konteks** — deskriptif (peta, tren, peringkat satu indikator). Boleh ada, tetapi: punya satu pertanyaan, **kalimat temuan dibangkitkan dari data oleh API** (mis. "Tertinggi: X (nn %); terendah: Y; perubahan vs tahun sebelumnya …"), bukan ditulis tangan, dan lolos "uji hapus".
- **Kualitas** — memperlihatkan keandalan data (heatmap sel tak tersedia, konsistensi). Ditaruh di halaman tema terkait atau Metodologi.

Batas per halaman tema: **5–8 chart**, maksimal **4 Konteks**. Jumlah **Inti** mengikuti data: minimal 2 bila ada cukup insight tervalidasi; jangan memaksakan chart Inti atau menaikkan status insight hanya untuk memenuhi kuota. Halaman boleh memiliki 1 Inti bila bukti memang terbatas, dengan catatan eksplisit. Quality Gate (`06-CHART-CATALOG.md`) berlaku untuk semuanya; untuk Konteks, butir 2 dipenuhi oleh kalimat temuan otomatis.

## 3. Aturan Dashboard (promosi, bukan duplikasi)
- Dashboard **hanya** memuat chart yang sudah ada di halaman tema (komponen & endpoint sama) + strip KPI + kartu insight.
- Skor promosi: kekuatan bukti (insight validated, ukuran efek, n) · cakupan (tahun & wilayah) · relevansi keputusan · tidak redundan. Maks. **2 chart per tema**, dengan **pengecualian eksplisit Status Gizi maks. 3**, total **6–8**, tiap chart punya tautan "Lihat detail →" ke halaman tema. Komposisi final 2026-12-13: **G1, G2, G4, M1, B1, S1** (+ **L3** setelah ADR-012); G3 tetap di Status Gizi, B2 tidak masuk Dashboard.
- KPI hanya dari indikator yang datanya solid; selalu tampilkan tahun & status (mis. "median 27 wilayah, 2024"). Nilai 0 stunting = tidak tersedia, bukan 0 %.

## 4. Slot chart per halaman (semua `candidate` sampai diuji di Fase 3b)
Kode: D=Dashboard, G=Gizi, M=Maternal, B=Bayi, S=Sanitasi, L=Layanan. "Jika valid" = tampil hanya bila uji menunjukkan pola yang bermakna. **Status final per slot (approved/rejected, tingkat, dan alasan) ada di `docs/11-PHASE3B-AUDIT.md` §4; tabel ini adalah slot awal.**

### Status Gizi (`/status-gizi`)
| ID | Chart | Data | Tingkat | Catatan |
|---|---|---|---|---|
| G1 | Peta koroplet stunting % + peringkat, slider tahun | #1 | Konteks | sel nol/tak tersedia = abu-abu berpola |
| G2 | Tren provinsi: median + pita IQR (+ versi berbobot) | #1,#2,#22 | Inti | tandai tahun dengan banyak data tak tersedia |
| G3 | Dumbbell perubahan awal→akhir per wilayah | #1 | Inti | pakai periode data lengkap; sebut tahun |
| G4 | Bubble: tingkat (%) vs beban (jumlah) | #1,#2 | Inti | beda prioritas tingkat vs beban |
| G5 | Heatmap wilayah × tahun | #1 | Inti/Kualitas | sel tak tersedia terlihat |
| G6 | Sebaran per tahun (boxplot) + ketimpangan (CV, P90÷P10) | #1 | Inti | σ-konvergensi |
| G7 | Gizi buruk per kategori, per 1.000 balita ditimbang (small multiples) | #3,#22 | Konteks | cek kelengkapan kategori & penyebut |
| G8 | Kurang gizi BB/U % vs stunting % | #4,#1,#22 | Inti jika valid | dua indikator berbeda; jangan disamakan |

### Ibu Hamil dan Persalinan (`/ibu-hamil-persalinan`)
| ID | Chart | Data | Tingkat | Catatan |
|---|---|---|---|---|
| M1 | Cascade K1→K4→K6 per wilayah (slope/bar bertahap) | #8 | Inti | K6 hanya 2022–2024; flag >100 % |
| M2 | Tren K1 & K4 provinsi + selisih K1−K4 | #8 | Konteks | `over_100_target_estimate` ditandai, tidak dipotong |
| M3 | Persalinan di fasyankes: peta + peringkat + tren | #6 | Konteks | satuan API salah (ORANG); pakai manifest |
| M4 | Cakupan tablet Fe per jenis | #7,#5 | Konteks (berisiko ditolak) | FE1 hanya sampai 2018 → mungkin disajikan sebagai arsip |
| M5 | Komplikasi per 100 ibu hamil (perkiraan), peringkat | #9,#5 | Konteks | angka estimasi; beri label "perkiraan" |
| M6 | Persalinan fasyankes vs BBLR | #6,#11 | Inti jika valid | lintas-tema |
| M7 | Beban ibu hamil: porsi tiap wilayah | #5 | Konteks | untuk membaca beban absolut |
| M8 | K4 vs stunting | #8,#1 | Inti jika valid | irisan tahun 2019–2024 |

### Bayi dan Pemberian ASI (`/bayi-asi`)
| ID | Chart | Data | Tingkat | Catatan |
|---|---|---|---|---|
| B1 | ASI eksklusif: peta + peringkat + tren | #10 | Konteks | 4 baris >100 % = flag invalid |
| B2 | IMD vs ASI eksklusif (hubungan praktik menyusui) | #14,#10 | Inti jika valid | asosiasi, bukan sebab |
| B3 | BBLR %: tren + peringkat | #11 | Konteks | |
| B4 | BBLR absolut (beban) = % × bayi lahir | #11,#13 | Inti | turunan; cek penyebut |
| B5 | ASI/IMD/BBLR vs stunting (scatter berfaset) | #10,#14,#11,#1 | Inti jika valid | rho + CI + n |
| B6 | Konsistensi ASI: persen vs jumlah | #10,#12 | Kualitas | |
| B7 | Tren jumlah bayi lahir | #13 | Konteks | penyebut penting |
| B8 | Heatmap z-score praktik bayi per wilayah | #10,#14,#11 | Konteks | |

### Sanitasi dan Infeksi (`/sanitasi-infeksi`)
| ID | Chart | Data | Tingkat | Catatan |
|---|---|---|---|---|
| S1 | Sanitasi layak: peta + peringkat + tren | #16 | Konteks | 2 baris >100 % invalid |
| S2 | Diare per 1.000 balita ditimbang: peta + peringkat | #15,#22 | Konteks | flag `bad_denominator` merambat |
| S3 | Sanitasi vs stunting | #16,#1 | Inti jika valid | |
| S4 | Sanitasi vs diare | #16,#15,#22 | Inti jika valid | |
| S5 | Kuadran: sanitasi rendah × stunting tinggi | #16,#1 | Inti | daftar wilayah prioritas WASH |
| S6 | Tren sanitasi & diare provinsi berdampingan | #16,#15 | Konteks | |
| S7 | Matriks kecil sanitasi–diare–stunting | #16,#15,#1 | Inti jika valid | tidak membuktikan mediasi |

### Layanan dan Pemantauan (`/layanan-pemantauan`)
| ID | Chart | Data | Tingkat | Catatan |
|---|---|---|---|---|
| L1 | Rasio kapasitas per beban (small multiples) | #17,#18,#19,#20,#22 | Inti/Konteks | per 10.000 balita ditimbang / 1.000 ibu hamil |
| L2 | % posyandu aktif = #18 ÷ #21: peringkat + tren | #18,#21 | Inti | |
| L3 | Kuadran beban vs kapasitas | turunan L1 + #1/#2 | Inti | wilayah beban tinggi–kapasitas rendah |
| L4 | Partisipasi penimbangan: tren + wilayah anomali | #22 | Konteks | penyebut janggal 2021 (Kuningan, Cirebon) ditandai |
| L5 | Heatmap z-score profil kapasitas per wilayah | #17–#20 | Konteks | |
| L6 | Posyandu aktif % / tenaga gizi vs stunting | #18,#20,#1 | Inti jika valid | |
| L7 | Tren stok puskesmas & posyandu | #17,#21 | Konteks | |

### Dashboard (`/`) — dipromosikan
D0 strip KPI · D1 peta stunting (G1) · D2 tren (G2) · D3 bubble (G4) · D4 cascade layanan ibu (M1) · D5 ASI eksklusif (B1) · D6 sanitasi (S1) · D7 kuadran kapasitas (L3, setelah ADR-012) · D8 kartu insight 3–6 · D9 ringkasan kualitas data → `/metodologi`.
G3 tetap di Status Gizi; B2 tidak masuk Dashboard. Daftar ini final untuk Fase 3b; perubahan berikutnya harus lewat review.

## 5. Strategi komponen (agar cepat & konsisten)
Bangun ±7 komponen chart yang dikonfigurasi lewat props, lalu halaman = komposisi:
`IndicatorMapRank` · `TrendBand` · `ChangeDumbbell` · `RelationScatter` · `HeatmapRegionYear` · `QuadrantChart` · `CascadeChart` · dan `InsightChart` sebagai pembungkus (judul, subjudul, sumber, flag, tabel alternatif).
Daftarkan **indikator turunan** (per 1.000, %, rasio kapasitas, BBLR absolut, …) sebagai indikator biasa di registri (`meta`/view) agar endpoint generik `/indicators/{key}/map|trend|summary` dan `/analytics/correlation` melayani semuanya tanpa endpoint baru per chart.

## 6. Tata letak halaman tema (templat)
1. Judul + satu kalimat ringkasan (dibangkitkan dari data) + filter tahun.
2. 2–3 KPI tema (dengan tahun & status data).
3. Baris 1: peta/peringkat indikator utama (selector indikator di dalam tema) | tren.
4. Baris 2: perubahan/ketimpangan | hubungan ke stunting (bila valid).
5. Baris 3: chart khusus tema.
6. Kotak **Catatan data**: flag yang relevan, definisi, sumber, tanggal sinkronisasi, tautan ke `/metodologi`.
Chart di bawah lipatan dimuat malas (lazy). Mobile: satu kolom, peringkat sebagai daftar.

## 7. Definisi selesai per halaman
Semua chart lolos Quality Gate · tiap chart punya state loading/error/kosong + tabel alternatif · angka di UI cocok dengan query DB · flag tampil · responsif 360 px & 1280 px · tes UI dasar · `06-CHART-CATALOG.md` dan `INSIGHT_LOG.md` diperbarui · fitur unduh CSV tidak ada (menunggu keputusan ToS).
