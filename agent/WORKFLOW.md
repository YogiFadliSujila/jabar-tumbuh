# WORKFLOW — Fase, Gerbang, dan Artefak

Kerjakan berurutan. Jangan mulai fase berikutnya sebelum gerbang fase sekarang terpenuhi. **STOP & REVIEW** = berhenti dan minta persetujuan manusia.

## Fase 0 — Bootstrap
Tujuan: repo siap kerja. Tugas: lihat `TASKS.md` T0.x.
Gerbang: `git status` bersih, struktur sesuai `AGENTS.md` §4, `make` target dasar ada, `.env` tidak ter-track.

## Fase 1 — Penemuan & Profil Data
Tujuan: **mengetahui data sebenarnya**, bukan asumsi.
- Ambil semua 22 API (seluruh halaman) ke `data/raw/` (tidak di-commit). Temukan parameter paginasi, kolom nilai/kategori, rentang tahun.
- Profil tiap dataset: jumlah baris, wilayah, tahun, tipe nilai, nilai hilang/nol/>100%, duplikat, outlier.
- Perbarui `config/datasets.yaml` (value_field, category_field, years, schema_verified: true) dan `docs/02-DATA-CATALOG.md` (§Hasil profil).
- Simpan fixture kecil (≤ 30 baris/dataset) di `backend/tests/fixtures/`.
- Periksa lisensi/syarat penggunaan data pada halaman dataset; catat.
Artefak: `docs/02-DATA-CATALOG.md` terisi, `scripts/profile_datasets.py`, laporan profil di `notebooks/` atau `docs/`.
**STOP & REVIEW 1:** manusia memeriksa profil & daftar masalah kualitas data.

## Fase 2 — Database & Ingestion
- Terapkan `0001_init.sql`; tambah migrasi untuk seed `meta.dataset` & `core.region`.
- Bangun `ingestion/`: fetch berhalaman (retry, timeout), simpan `raw.snapshot` (hash untuk deteksi perubahan), normalisasi ke `core.observation` (upsert idempoten), pasang flag kualitas, catat `meta.sync_run`.
Gerbang: `make sync` dua kali berturut-turut → hasil identik (idempoten); jumlah baris `core.observation` per dataset = `total_data` sumber (dikurangi baris yang ditolak, tercatat alasannya); tes ingestion hijau.

## Fase 3 — Analitik & Penemuan Insight
Ikuti `docs/05-ANALYSIS-PLAYBOOK.md`. Hasilkan indikator turunan, uji hipotesis kandidat di `docs/06-CHART-CATALOG.md`, catat di `agent/INSIGHT_LOG.md`.
Gerbang: ≥ 10 insight berstatus *validated* dengan bukti; setiap chart di katalog punya status (`approved` / `rejected` + alasan).
**STOP & REVIEW 2:** manusia menyetujui daftar chart final sebelum UI dibangun.

## Fase 4 — API
Implementasi `docs/04-API-SPEC.md`: endpoint, validasi, cache, rate limit, OpenAPI. Tes kontrak untuk tiap endpoint.
Gerbang: semua endpoint berstatus 200 dengan data nyata; cache hit terbukti (header/meta); `make test` hijau.

## Fase 5 — Frontend
Ikuti `docs/07-FRONTEND-GUIDE.md`. Scaffold dengan CLI resmi (jangan menulis package.json dari ingatan). Bangun halaman sesuai chart *approved*.
Gerbang: semua chart lolos Quality Gate, state loading/error/kosong ada, responsif, screenshot QA.
**STOP & REVIEW 3:** manusia menilai UI & narasi insight.

## Fase 6 — Integrasi & QA
Uji ujung-ke-ujung, performa, aksesibilitas, keamanan (`docs/09-QUALITY-AND-TESTING.md`).

## Fase 7 — Deploy & Serah Terima
Ikuti `docs/08-DEPLOYMENT.md`. Smoke test produksi, perbarui README (URL, cara sync), dokumentasi metodologi di halaman "Metodologi & Kualitas Data".
**STOP & REVIEW 4:** manusia menyetujui rilis.

## Aturan lintas fase
- Setiap akhir sesi: perbarui `agent/PROGRESS.md`.
- Temuan data yang mengubah rencana → catat di `DECISIONS.md` dan, bila perlu, perbarui dokumen terkait pada commit yang sama.
