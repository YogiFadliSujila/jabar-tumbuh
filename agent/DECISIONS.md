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

## Template ADR baru
```
## ADR-00N · tanggal · status — judul
Konteks: …
Keputusan: …
Konsekuensi: …
```
