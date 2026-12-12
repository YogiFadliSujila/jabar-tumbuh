# AGENTS.md — Aturan Kerja Agent AI

Proyek: **Dashboard Insight Stunting & Gizi Jawa Barat** (22 dataset Galura Jabar).
Stack: FastAPI · React · Supabase (Postgres) · Render · Vercel. Alur data: **Galura API → Supabase → cache → API kita → React**.

> File ini adalah pintu masuk. Jangan membaca seluruh repo. Ikuti urutan baca di bawah.

## 0. Urutan baca (setiap sesi baru)
1. `AGENTS.md` (ini)
2. `agent/PROGRESS.md` → ketahui posisi terakhir dan tugas berikutnya
3. `agent/WORKFLOW.md` → bagian fase yang sedang aktif saja
4. Dokumen spesifik tugas (tabel di bawah). Baca hanya yang relevan.

| Jika tugasnya… | Baca |
|---|---|
| Memahami tujuan/ruang lingkup | `docs/00-PROJECT-BRIEF.md` |
| Arsitektur, cache, alur sync | `docs/01-ARCHITECTURE.md` |
| Data, kolom, kualitas, relasi antar-dataset | `docs/02-DATA-CATALOG.md`, `config/datasets.yaml` |
| Database / migrasi | `docs/03-DATABASE-SCHEMA.md`, `supabase/migrations/` |
| Endpoint & kontrak respons | `docs/04-API-SPEC.md` |
| Eksplorasi data & mencari insight | `docs/05-ANALYSIS-PLAYBOOK.md`, `agent/INSIGHT_LOG.md` |
| Memilih/membuat chart | `docs/06-CHART-CATALOG.md`, `docs/07-FRONTEND-GUIDE.md` |
| Deploy | `docs/08-DEPLOYMENT.md` |
| Tes, QA, keamanan, definisi selesai | `docs/09-QUALITY-AND-TESTING.md` |

## 1. Misi
Membangun dashboard interaktif yang menyajikan **insight bermakna** dari data stunting & gizi — bukan sekadar menampilkan semua kolom. Setiap chart harus lolos *Quality Gate* (`docs/06-CHART-CATALOG.md`). Chart tanpa temuan = dibuang.

## 2. Aturan emas (tidak boleh dilanggar)
1. **Jangan mengarang data atau angka.** Setiap angka di UI/dokumen harus berasal dari database dan bisa ditelusuri ke query/skrip. Jika data tidak ada, katakan tidak ada.
2. **Jangan menebak struktur API/kolom.** Periksa respons asli (Fase 1) lalu catat di `docs/02-DATA-CATALOG.md`. Dataset bertanda `schema_verified: false` belum boleh diasumsikan.
3. **Frontend tidak pernah memanggil Galura.** Hanya job sinkronisasi (backend) yang memanggil Galura. Request pengguna hanya menyentuh cache/DB.
4. **Normalisasi sebelum membandingkan wilayah.** Jangan membandingkan hitungan mentah antar kab/kota (populasi berbeda). Pakai persentase/rasio; lihat `docs/02-DATA-CATALOG.md` §Denominator.
5. **Hormati flag kualitas data** (`suspect_zero`, `over_100`, `outlier`, …). Jangan menghapus diam-diam; tampilkan atau jelaskan perlakuannya.
6. **Jangan commit rahasia.** `.env` di-gitignore. Hanya `.env.example` yang dikomit. Kunci `service_role`/password DB tidak pernah ke frontend.
7. **Satu tugas, satu perubahan kecil, satu commit.** Jalankan tes/lint sebelum menyatakan selesai.
8. **Jangan menambah dependensi tanpa alasan.** Catat alasan di `agent/DECISIONS.md`. Jangan menebak nomor versi; pasang versi stabil terbaru lalu kunci lewat lockfile.
9. **Klaim statistik harus jujur:** sebut n, metode, dan batasannya. Korelasi ≠ sebab-akibat; data level wilayah ≠ kesimpulan tingkat individu.
10. **Cantumkan sumber** di UI: "Sumber: Galura Jabar (Pemerintah Provinsi Jawa Barat)" + tanggal sinkronisasi terakhir. Verifikasi syarat lisensi dataset (Fase 1).

## 3. Keputusan default (ubah hanya lewat `agent/DECISIONS.md`)
- Bahasa: UI & dokumen **Indonesia**; kode, nama variabel, komentar teknis, pesan commit **Inggris**.
- Backend: Python, FastAPI, Pydantic v2, SQLAlchemy 2 (Core/raw SQL, **tanpa** auto-create tabel), psycopg, pandas/scipy untuk analitik.
- Migrasi: SQL murni di `supabase/migrations/` (urut `000N_nama.sql`).
- Cache: antarmuka `CacheBackend` dengan implementasi `memory` (default) dan `redis`; kunci memuat `data_version`.
- Frontend: React + TypeScript + Vite, TanStack Query, React Router, Tailwind CSS, Apache ECharts untuk chart & peta. Tipe API dibangkitkan dari OpenAPI.
- Deploy: API di Render, frontend di Vercel, DB di Supabase.

## 4. Struktur repo
```
AGENTS.md  README.md  Makefile  render.yaml  .env.example
agent/      PROGRESS · WORKFLOW · TASKS · PROMPTS · DECISIONS · INSIGHT_LOG
docs/       00..09 panduan
config/     datasets.yaml (manifest 22 dataset)
supabase/   migrations/
backend/    app/{api,core,db,ingestion,analytics,cache,schemas}  tests/
frontend/   (di-scaffold Fase 5)  vercel.json
scripts/    notebooks/  data/raw/ (tidak di-commit)
```

## 5. Perintah umum
`make setup` · `make api` · `make web` · `make test` · `make lint` · `make sync`
Jika perintah belum ada karena fasenya belum dikerjakan, buat dulu sesuai `agent/TASKS.md`, jangan melompat fase.

## 6. Konvensi
- Commit: Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`), ≤ 72 karakter di baris pertama.
- Python: `ruff` (lint+format), type hints wajib untuk fungsi publik. TS: `strict: true`.
- Endpoint selalu di bawah `/api/v1`. Respons mengikuti envelope di `docs/04-API-SPEC.md`.
- Tidak ada angka ajaib: ambang (mis. outlier, jumlah klaster) disimpan di `backend/app/core/config.py` atau `config/` dan didokumentasikan.
- Tidak ada `print` di kode produksi; pakai logging.

## 7. Laporan setelah setiap tugas (tempel ke `agent/PROGRESS.md`)
```
### [ID tugas] judul — tanggal
Selesai: …
File diubah: …
Verifikasi: (perintah + hasil singkat)
Asumsi/keputusan: …
Risiko/catatan: …
Berikutnya: …
```

## 8. Berhenti dan tanya manusia bila…
- gerbang fase (`agent/WORKFLOW.md`) ditandai **STOP & REVIEW**;
- perlu mengubah stack, skema yang sudah ter-deploy, atau menghapus data;
- struktur API berbeda dari dokumentasi, atau ada indikasi lisensi/ToS membatasi penggunaan;
- dua kali percobaan memperbaiki masalah yang sama gagal (jelaskan apa yang dicoba).
Untuk keputusan kecil berisiko rendah: ambil keputusan terbaik, catat di `agent/DECISIONS.md`, lanjutkan.

## 9. Higiene konteks (penting untuk model cepat/ringan)
- Jangan memuat file data besar ke konteks; ambil ringkasan (`head`, `describe`, `COUNT(*)`).
- Kerjakan satu fase pada satu waktu; akhiri sesi dengan memperbarui `agent/PROGRESS.md` agar sesi berikutnya bisa lanjut tanpa riwayat chat.
- Jika konteks terasa penuh: ringkas keadaan ke `PROGRESS.md`, lalu mulai sesi baru dengan `agent/PROMPTS.md` → "Prompt lanjut sesi".
- Jika agent mendukung input gambar, gunakan screenshot untuk QA visual chart (lihat `docs/09-QUALITY-AND-TESTING.md`).
