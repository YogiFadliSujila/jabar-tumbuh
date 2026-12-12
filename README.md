# Dashboard Insight Stunting & Gizi Jawa Barat

Template proyek kerja untuk membangun dashboard interaktif dari 22 dataset Galura Jabar dengan bantuan agent AI.

**Alur:** Galura API → (sinkronisasi) → Supabase Postgres → cache → FastAPI (Render) → React (Vercel)

## Mulai dari folder ini
1. Salin folder ke lokasi kerja, lalu `git init` dan commit pertama (`chore: initial template`).
2. Buat repo GitHub (privat/publik) dan push — Render & Vercel men-deploy dari repo.
3. Salin `.env.example` → `.env` (jangan di-commit) dan isi setelah akun Supabase siap.
4. Buka agent AI Anda di folder ini. Pastikan agent membaca `AGENTS.md` (jika tool Anda memakai nama file aturan lain, salin isinya ke nama tersebut).
5. Tempel **Prompt Kickoff** dari `agent/PROMPTS.md` sebagai pesan pertama.
6. Agent bekerja per fase (`agent/WORKFLOW.md`). Pada gerbang **STOP & REVIEW**, Anda memeriksa hasil sebelum lanjut.

## Peran Anda (manusia)
- Membuat akun & proyek Supabase, Render, Vercel (agent tidak boleh memegang kredensial akun).
- Menyetujui gerbang fase: setelah profil data (Fase 1), daftar insight/chart (Fase 3), UI (Fase 5), dan deploy (Fase 7).
- Memutuskan perubahan stack/skema yang diminta agent.

## Prasyarat & perintah pengembangan
- Python 3.12 (venv proyek: `backend/.venv`).
- GNU Make. Windows: `winget install --id ezwinports.make --exact` lalu buka terminal baru.
- Git.

```bash
cp .env.example .env    # isi kredensial; .env tidak pernah di-commit
make setup              # venv + dependensi produksi (requirements.txt)
make setup-dev          # tambahan lokal: curl_cffi + pip-tools (ingestion/sync)
make api                # http://localhost:8000/health
make test
make lint
make lock               # regenerasi requirements.txt + requirements-dev.txt
make migrate            # terapkan migrasi SQL (butuh DATABASE_URL)
```

Makefile memilih executable venv sesuai OS: `backend\.venv\Scripts\python.exe` di Windows,
`backend/.venv/bin/python` di Linux/macOS. Target frontend otomatis dilewati sampai Fase 5.

**Penting:** sinkronisasi Galura hanya dijalankan dari mesin lokal/CI dengan `make setup-dev`.
Render hanya menjalankan API baca dan **tidak pernah** fetch Galura (ADR-008); `curl_cffi`
tidak masuk `requirements.txt` produksi.

## Peta dokumen
`AGENTS.md` aturan agent · `agent/` alur kerja, tugas, prompt, log · `docs/` panduan teknis & analitik · `config/datasets.yaml` manifest dataset.

## Status
Lihat `agent/PROGRESS.md`.
