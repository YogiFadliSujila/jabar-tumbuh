# DECISIONS — Catatan Keputusan (ADR ringkas)
Format: `ADR-NNN · tanggal · status (diusulkan|diterima|digantikan)` → Konteks · Keputusan · Konsekuensi.

## ADR-001 · 2026-12-12 · diterima — Sumber kebenaran skema = SQL migrasi
Konteks: Supabase Postgres dipakai; ORM auto-create berisiko menyimpang dari produksi.
Keputusan: skema hanya diubah lewat `supabase/migrations/000N_*.sql`. Query memakai SQLAlchemy Core/raw SQL.
Konsekuensi: perubahan skema selalu terlacak di git; tidak ada `create_all()`.

## ADR-002 · 2026-12-12 · diterima — Model data long/tidy tunggal
Konteks: 22 dataset berbeda bentuk (ada yang punya kolom kategori).
Keputusan: semua nilai masuk `core.observation(dataset_key, region_code, year, category, value, flags)`; metadata indikator di `meta.dataset`.
Konsekuensi: API & chart generik; dataset baru = baris manifest + (bila perlu) pemetaan kolom.

## ADR-003 · 2026-12-12 · diterima — Request pengguna tidak pernah menyentuh Galura
Keputusan: hanya job sinkronisasi yang memanggil Galura; API melayani dari DB/cache. Jika Galura mati, dashboard tetap hidup dengan snapshot terakhir.

## ADR-004 · 2026-12-12 · diterima — Cache dengan antarmuka ganda
Keputusan: `CacheBackend` (`memory` default, `redis` opsional). Kunci cache memuat `data_version` (id sync sukses terakhir) sehingga invalidasi otomatis setelah sinkronisasi.

## ADR-005 · 2026-12-12 · diusulkan — Apache ECharts untuk chart & peta
Alasan: satu pustaka untuk garis, heatmap, boxplot, scatter, radar, sankey, dan peta koroplet (registerMap + GeoJSON). Alternatif: Recharts + Leaflet. Ubah hanya bila ada alasan teknis; catat di sini.

## ADR-006 · 2026-12-12 · diterima — curl_cffi untuk akses API Galura
Konteks: `https://galura.jabarprov.go.id/api/bigdata/...` dilindungi Cloudflare. `httpx` 0.29 dan `curl` tanpa header browser menerima 403 challenge; `curl` dengan header browser dan `curl_cffi` 0.17.1 (`impersonate="chrome"`) menerima 200 JSON.
Keputusan: klien ingestion memakai `curl_cffi.requests.Session(impersonate="chrome")`, timeout 30 dtk, throttle default 0,5 dtk antar-request, retry terbatas untuk 429/5xx (bukan 403), dan validasi amplop/pagination. Dependensi dicatat di `requirements.in`.
Konsekuensi: satu dependensi tambahan dan ketergantungan pada perilaku Cloudflare; bila akses berubah, sync gagal tercatat dan dashboard memakai snapshot terakhir. Tidak ada bypass CAPTCHA/JS challenge; hanya fingerprint browser. Dilarang untuk penggunaan komersial (ADR-007).

## ADR-007 · 2026-12-12 · diterima — penggunaan data Galura non-komersial
Konteks: Ketentuan Penggunaan Galura (4 Mei 2026) membatasi penggunaan pada non-komersial pribadi dan melarang pengambilan data dengan skrip secara melawan hukum; portal adalah data terbuka resmi. Pemilik proyek mengonfirmasi proyek non-komersial pada 2026-12-12 setelah temuan ini.
Keputusan: data hanya dipakai untuk dashboard non-komersial, dengan atribusi "Sumber: Galura Jabar (Pemerintah Provinsi Jawa Barat)" + tanggal sinkronisasi, rate limit sopan, dan tanpa menjual/mensublisensikan data mentah. Bila tujuan berubah menjadi komersial atau publik luas, minta izin Diskominfo Jabar (`data@jabarprov.go.id`) lebih dulu.
Konsekuensi: risiko kepatuhan ditanggung pemilik proyek; halaman Metodologi wajib mencantumkan syarat ini; tinjau ulang sebelum deploy publik.

## ADR-008 · 2026-12-12 · diterima — Render read-only; sync Galura di luar Render
Konteks: review gerbang meminta fetch Galura tidak dijalankan dari Render; Cloudflare menolak `httpx`, sedangkan `curl_cffi` hanya alat lokal.
Keputusan: `curl_cffi` dipindah ke `requirements-dev.in` (tidak ada di `requirements.txt` produksi). Klien memakai transport pluggable (`CurlCffiSession` untuk lokal/CI, `HttpxSession` fallback) dan session dapat di-inject untuk tes. Render hanya menjalankan API baca; `SYNC_ENABLED=false` default, endpoint admin sync nonaktif di produksi. Sync dijalankan lokal/CI dengan `make setup-dev` + `make sync`.
Konsekuensi: image Render tanpa dependensi browser; job sync butuh akses DB dari runner; dokumentasi deploy/arsitektur diperbarui. Jika `curl_cffi` tidak terpasang, klien lokal memberi peringatan dan fallback ke `httpx` (kemungkinan 403).

## ADR-009 · 2026-12-12 · diterima — Taksonomi nilai persen >100
Konteks: 139 nilai ANC, 27 persalinan, 4 ASI, 2 sanitasi, 1 IMD melebihi 100%; sebagian karena sasaran/penyebut estimasi, sebagian mungkin error.
Keputusan: nilai persen `100 < v <= 200` diberi flag `over_100_target_estimate` (plausibel sebagai estimasi sasaran, tetap ditampilkan dengan catatan); `v > 200` atau `v < 0` diberi `over_100_invalid`. Tidak ada pemotongan nilai. Ambang 200 adalah aturan screening yang dapat diubah di `backend/app/core/config.py`, bukan definisi klinis. Sebaran per dataset dilaporkan di `notebooks/profile_datasets.md`.
Konsekuensi: flag lama `over_100` tidak dipakai lagi; analitik default harus menyatakan kebijakan terhadap kedua flag; UI wajib menampilkan catatan penyebut estimasi.

## ADR-010 · 2026-12-12 · diterima — Deteksi & propagasi `bad_denominator`
Konteks: dua nilai `balita_ditimbang_count` 2021 tidak masuk akal (Kuningan 62, Cirebon 142); `bayi_lahir_count` memiliki perubahan tahunan ekstrem; `ibu_hamil_count` bersih.
Keputusan: `bad_denominator` untuk nilai non-positif, hilang, atau <1% median wilayah (khusus balita ditimbang: <1.000); `denominator_volatility` untuk nilai **<0,30× atau >4× median wilayah sendiri** (bukan perubahan tahunan), sehingga tahun yang menyimpang ditandai dan tahun pemulihan berikutnya tidak otomatis ter-flag. Keduanya dipropagasikan ke setiap indikator turunan yang memakai penyebut tersebut; baris tidak dihapus. Audit: `notebooks/denominator_audit.md`.
Konsekuensi: rasio turunan dari baris ber-flag tidak masuk analitik default; visualisasi yang memakai baris tersebut wajib menampilkan penanda. Ambang dapat diubah lewat config dan harus diuji.

## ADR-011 · 2026-12-12 · diterima — Perbaikan format ribuan pada nilai count
Konteks: empat nilai `underweight_bbu_count` dari API terserialisasi sebagai float `14.962`, `5.964`, `5.845`, `8.001` — jelas mewakili 14.962, 5.964, 5.845, 8.001, bukan pecahan balita.
Keputusan: untuk `value_type=count`, float dengan tepat tiga digit pecahan dan bagian bulat ≥1 dianggap ribuan (×1000) dan diberi flag `number_format_repaired`; pola pecahan lain (mis. 1,5) gagal keras. Nilai persen tidak diperlakukan sebagai ribuan.
Konsekuensi: empat baris menjadi 14.962/5.964/5.845/8.001 dengan flag transparan; laporan profil mentah masih menampilkan bentuk asli. Tidak ada nilai yang dihapus.

## ADR-012 - 2026-12-13 - diterima sementara - Penyebut stabil untuk rasio kapasitas
Konteks: rasio kapasitas memakai `balita_ditimbang_count` sebagai penyebut. Jumlah ini turun 6,7% median per wilayah (2019-2023) dan 14,9% (2019-2024), sehingga rasio per 10.000 "balita" menggelembung ketika cakupan penimbangan turun. Uji 2026-12-13: rasio `ibu_hamil_count`/`bayi_lahir_count` median 1,08 (P10 0,96; P90 1,18), konsisten dengan angka sasaran kehamilan; rasio `balita_ditimbang_count`/`bayi_lahir_count` stabil 3,72 (2019) ke 3,78 (2023). Korelasi dua-way rasio puskesmas dengan stunting: per 10.000 ditimbang -0,088 (p=0,325); per 1.000 bayi lahir +0,046 (p=0,607) - keduanya null, tetapi level rasio berbeda.
Keputusan (disetujui sementara 2026-12-13): (1) jangan memakai `balita_ditimbang_count` sebagai penyebut populasi untuk rasio kapasitas; gunakan hanya sebagai indikator cakupan/aktivitas (L4, label "jumlah tercatat, bukan cakupan"); (2) rasio "per 1.000 bayi lahir" **hanya untuk perbandingan antarwilayah pada satu tahun**; tren kapasitas ditampilkan sebagai **jumlah absolut**, bukan rasio; (3) periksa ketersediaan `bayi_lahir_count` per tahun/wilayah dan pakai tahun terbaru yang lengkap untuk L3, tulis tahunnya; (4) label wajib: **"bayi lahir ≠ populasi balita"**; (5) rasio maternal tetap memakai `ibu_hamil_count` (per 1.000 ibu hamil); kesimpulan `ibu_hamil_count`/`bayi_lahir_count` ditulis **"konsisten dengan angka sasaran"**, bukan terbukti; (6) setiap chart menampilkan penyebut dan tahun.
Konsekuensi: L3 memakai `bayi_lahir_count` tahun terbaru lengkap (2019–2023; 2023 n=26 setelah flag volatility) dan label di atas; L1 tidak memakai rasio per 10.000 balita. Data populasi balita BPS tetap diperlukan untuk klaim populasi; lihat ADR-013. Angka lama disimpan untuk audit.

## ADR-013 - 2026-12-13 - diusulkan - Data populasi balita BPS untuk penyebut kapasitas
Konteks: ADR-012 hanya menyetujui penyebut `bayi_lahir_count` sebagai solusi sementara. Rasio kapasitas yang benar untuk layanan balita memerlukan populasi balita (0–59 bulan) per kabupaten/kota/tahun, bukan bayi lahir atau balita ditimbang.
Keputusan yang diusulkan: cari dan impor data populasi balita BPS (atau sumber resmi lain) per kab/kota/tahun; periksa lisensi/ToS dan atribusi sebelum impor; daftarkan sebagai dataset/registry baru; gunakan sebagai penyebut rasio kapasitas setelah validasi. Jangan mencampur data BPS dengan data Galura tanpa catatan sumber.
Konsekuensi: perlu sumber eksternal, pemetaan kode wilayah, dan uji paritas; sampai tersedia, L3 tetap memakai `bayi_lahir_count` dengan label "bayi lahir ≠ populasi balita". Jika lisensi tidak mengizinkan, L3 tetap deskriptif dan tidak mengklaim kecukupan kapasitas.

## ADR-014 - 2026-12-13 - diterima - Banner survei, series_break, dan G8 sebagai konteks
Konteks: angka stunting layanan (6,93% berbobot 2019; 4,97% 2024) jauh di bawah prevalensi survei (SSGI 2021 24,5%; SSGI 2022 20,2%; SKI 2023 21,7%). Pembaca awam dapat menyimpulkan target nasional tercapai. Selain itu, beberapa deret wilayah patah tajam saat penyebut stabil (Kab. Bogor 2023: 4,78%->1,59%; denominator +4,7%), sehingga perubahan endpoint dapat terbaca sebagai prestasi. G8 (underweight vs stunting) juga berisiko dibaca sebagai determinan.
Keputusan: (1) Dashboard dan Status Gizi wajib menampilkan banner "Bukan prevalensi survei (SSGI/SKI)" dengan sumber/tahun survei; tidak ada KPI/teks yang menyiratkan target nasional tercapai. (2) Tambah flag diagnostik `series_break`: perubahan `stunting_pct` >=50% year-over-year saat `balita_ditimbang_count` bergerak <=10%; nilai tidak dihapus; flag berlaku pada tahun patahan + satu tahun sesudahnya. (3) Wilayah ber-`series_break` tidak dipakai untuk judul "terbaik/terburuk" pada G1/G3/G4; tetap ditampilkan dengan badge. (4) G8 diturunkan ke Konteks dan diubah menjadi analisis residual wilayah yang menyimpang dari pola underweight-stunting. (5) Anomali Karawang (+47.156; +42,9%) dicatat di Metodologi sebagai kemungkinan perluasan cakupan.
Konsekuensi: G3 2019->2024 menghitung judul dari 18 wilayah tanpa patahan (15 membaik, 3 memburuk, 9 dikecualikan); L3 wajib menandai Bogor 6.231 sebagai angka sesudah patahan 2022->2023. Ambang 50%/10% dapat diubah di `backend/app/core/config.py` dan harus diuji. Flag dihitung saat baca; tidak perlu migrasi/re-ingest. Preview lama tetap menampilkan penanda karena UI menghitung aturan yang sama dari observasi mentah.

## Template ADR baru
```
## ADR-00N · tanggal · status — judul
Konteks: …
Keputusan: …
Konsekuensi: …
```
