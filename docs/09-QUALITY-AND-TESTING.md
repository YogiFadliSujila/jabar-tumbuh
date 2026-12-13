# 09 — Kualitas, Pengujian, Keamanan, Definisi Selesai

## Piramida tes
| Lapisan | Alat | Cakupan minimum |
|---|---|---|
| Unit | pytest / Vitest | normalisasi & flag, rumus turunan, util format, fungsi statistik (dengan kasus tepi) |
| Data | pytest + DB uji | jumlah baris = `total_data`; kunci unik; 27 wilayah valid; rentang tahun; nol/>100 terflag |
| Kontrak API | pytest + TestClient | tiap endpoint: 200, bentuk respons, 422 untuk parameter salah, header cache |
| Integrasi | pytest | ingest dari fixture (respx) → DB → API |
| UI | Vitest + Testing Library | komponen chart: loading/error/kosong, judul=temuan, sumber tampil |
| E2E | Playwright | alur utama: buka ringkasan → ubah tahun → peta & tren → Metodologi; banner survei, penanda `series_break`, dan catatan Karawang |

**CI:** job backend menyediakan service `postgres:16`, menjalankan migrasi `0001`–`0004`, mengisi **data sintetis** via `scripts/seed_ci_db.py`, lalu `pytest` dengan `REQUIRE_DB_TESTS=1`. Tes kontrak tidak boleh skip diam-diam; tes integrasi `test_ingestion_db.py` dijalankan pada langkah terpisah setelahnya. Job frontend menjalankan `npm ci`, `npm run lint`, `npm run build` (flag tema aktif), API dengan DB sintetis, lalu **Playwright 18 tes**. Seed sintetis bukan data Galura dan tidak disimpan di repo.

## Tes data wajib (regresi kualitas)
- Idempotensi: ingest 2× → baris identik.
- Konservasi: baris ingest = baris sumber − baris ditolak (tercatat alasan).
- Tidak ada `value` NaN/inf; konversi string→numeric aman (koma/spasi/kosong ditangani eksplisit).
- Konsistensi turunan: rumus rasio tidak membagi nol (hasil null + flag).
- Analitik deterministik: seed tetap untuk klaster/bootstrap; hasil sama antar-run.

## Keamanan (checklist)
- [x] Tidak ada rahasia di git (`git log -p` bersih; `.env` ter-ignore)
- [x] RLS aktif; browser tidak punya akses DB langsung (Supabase; API server-side)
- [x] CORS allowlist ketat; rate limit aktif; `admin/sync` butuh token & log (sync API sengaja 403/501; CLI lokal)
- [x] Parameter divalidasi (Pydantic); query terparameterisasi (tanpa string-concat SQL dari input pengguna)
- [x] Error tidak membocorkan DSN/stack trace di produksi (handler generik)
- [x] Dependensi diperiksa: `npm audit --omit=dev` 0 kerentanan; `pip check` bersih; versi dikunci (`requirements*.txt`, `package-lock.json`)
- [ ] Header keamanan dasar di frontend (CSP sederhana, tanpa inline script tak perlu) — X-Content-Type-Options/Referrer-Policy/X-Frame-Options ada; CSP belum (perlu domain API produksi)

## Aksesibilitas & performa
- Kontras AA; navigasi keyboard; `aria-label` chart; alternatif tabel; tidak bergantung pada warna saja.
- Anggaran: LCP wajar di jaringan seluler; bundel awal ringan (lazy-load chart); P95 API cache-hit < 500 ms.

## Definisi Selesai (per tugas)
1. Perilaku sesuai dokumen; dokumen diperbarui bila perilaku berubah.
2. Tes baru/ubahan ada dan hijau; `make lint` & `make test` lolos.
3. Tidak ada rahasia/berkas besar di diff.
4. Angka di UI/dokumen dapat ditelusuri ke query/skrip.
5. `agent/PROGRESS.md` diperbarui memakai format laporan.

## Definisi Selesai (rilis)
- Semua gerbang STOP & REVIEW disetujui · smoke test produksi lulus · halaman Metodologi lengkap (sumber, definisi, keterbatasan, flag kualitas, tanggal sync, lisensi) · README berisi cara menjalankan ulang dari nol.
