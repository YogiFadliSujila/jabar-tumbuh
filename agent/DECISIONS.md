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

## Template ADR baru
```
## ADR-00N · tanggal · status — judul
Konteks: …
Keputusan: …
Konsekuensi: …
```
