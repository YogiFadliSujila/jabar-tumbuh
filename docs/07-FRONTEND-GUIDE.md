# 07 — Panduan Frontend (React + TypeScript + Vite)

## Prinsip
Chart hanya dari daftar **approved** (`06-CHART-CATALOG.md`). UI bercerita: kartu insight di depan, bukti (chart) di bawahnya, metodologi mudah dijangkau.

## Setup
- Scaffold dengan CLI resmi (`npm create vite@latest frontend -- --template react-ts`), bukan menulis `package.json` dari ingatan. Kunci versi lewat lockfile.
- Tambah: Tailwind CSS, React Router, TanStack Query, ECharts (`echarts` + pembungkus React ringan atau pakai langsung), `openapi-typescript` (tipe dari `backend/openapi.json`), Vitest + Testing Library, Playwright.
- Env: `VITE_API_BASE_URL` saja. Tidak ada rahasia di frontend.

## Struktur yang disarankan
```
frontend/src/
  api/          klien bertipe + hook TanStack Query (satu hook per endpoint)
  components/   Layout, FilterBar, InsightCard, InsightChart, ChoroplethMap, DataTable, FlagBadge, SourceNote, Skeleton, ErrorState, EmptyState
  features/     ringkasan/ peta-tren/ ketimpangan/ determinan/ layanan/ kapasitas/ kualitas-data/ explorer/
  lib/          format (id-ID), warna, ekspor, util
  geo/          jabar-kabkota.geojson (disederhanakan) + pemetaan kode wilayah
  routes.tsx    main.tsx
```

## Halaman
1. **Ringkasan** — KPI (tren provinsi, wilayah terbaik/terburuk, tahun data), 3–6 kartu insight, daftar prioritas.
2. **Peta & Tren** — koroplet + slider tahun + garis tren (C01–C03).
3. **Ketimpangan** — C04, C05, C08.
4. **Determinan** — C10–C14 (asosiasi; beri label "bukan bukti sebab-akibat").
5. **Layanan Ibu & Bayi** — C15–C17, C20.
6. **Kapasitas** — C18–C19.
7. **Kualitas Data & Metodologi** — C06, C07, sumber, definisi, keterbatasan, tanggal sinkronisasi, tautan dataset.
8. **Data Explorer** — tabel terfilter; tombol **unduh CSV ditahan** sampai ketentuan penggunaan Galura diperiksa manusia (syarat review 8). Jangan menambahkan endpoint/unduhan sebelum itu.
Filter global (tahun, wilayah, indikator) disimpan di **query string URL** agar tautan bisa dibagikan.

## Komponen `InsightChart` (kontrak)
Props: `title` (kalimat temuan), `subtitle` (metode, n, periode), `source`, `note`/`flags`, `data`, `render`. Wajib menyediakan: state **loading** (skeleton), **error** (pesan + coba lagi), **kosong**, tombol **lihat sebagai tabel**, dan `aria-label` ringkas. Tooltip memuat nilai + satuan + flag.

## Aturan visual
- Palet: ramah buta warna; skala **sekuensial** untuk persen/rasio, **divergen** hanya jika ada titik tengah bermakna (mis. 0 perubahan). Jangan mengandalkan warna saja (tambah bentuk/label/pola).
- Arah baik/buruk konsisten (mis. nilai "lebih buruk" = warna lebih tua pada skala yang sama untuk semua chart).
- Angka & tanggal berformat `id-ID` (koma desimal, pemisah ribuan titik). Satuan selalu tampil.
- Sumbu: bar mulai dari nol; label wilayah dipendekkan konsisten ("Kab." / "Kota").
- Tipografi terbaca; kontras memenuhi WCAG AA; target sentuh memadai di mobile.
- Sorot, jangan ramaikan: satu pesan per chart; anotasi untuk titik kunci.

## Peta
- Batas kab/kota Jabar harus dicari dari sumber resmi/terbuka; **verifikasi lisensi** dan catat sumber. Sederhanakan geometri (mis. mapshaper) agar ringan; cocokkan ke `kode_kabupaten_kota`.
- Koroplet hanya untuk persen/rasio. Wilayah tanpa data/ber-flag diberi pola/abu-abu + legenda.

## Performa
Lazy-load rute & chart berat; `staleTime` TanStack Query panjang (data tahunan); pisahkan bundel ECharts; GeoJSON < ~300 KB setelah disederhanakan bila memungkinkan; jangan merender ribuan titik.

## Cold start API
Saat permintaan pertama lambat: tampilkan skeleton + pesan "Server sedang disiapkan, mohon tunggu…", retry otomatis dengan backoff, batas waktu jelas, lalu pesan galat yang ramah.

## QA visual
Jika agent mendukung gambar: ambil screenshot tiap halaman (Playwright, 360 px & 1280 px) → periksa label terpotong, skala menyesatkan, kontras, chart kosong. Simpan ke `frontend/e2e/screenshots/` (di-ignore bila besar).
