# PROGRESS — Log Kerja Agent
Entri terbaru di ATAS. Format laporan: lihat `AGENTS.md` §7. Jaga tetap ringkas; ringkas entri lama bila > 200 baris.

## Status saat ini
- Fase aktif: **0 — Bootstrap**
- Tugas berikutnya: **T0.2**
- Blocker: —
- Terakhir diverifikasi: 2026-12-12 (T0.1)

## Catatan awal (dari penyusun template)
- Dua API sudah diperiksa manual: `stunting_pct` dan `anc_visit_pct`. Hasil ada di `docs/02-DATA-CATALOG.md` §Fakta terverifikasi. 20 dataset lain **belum** diperiksa.
- Parameter paginasi belum diketahui; respons menampilkan `per_page=100`.

## Log
### [T0.1] bootstrap repo & commit awal template — 2026-12-12
Selesai: repo Git pada branch `main` diinisialisasi; seluruh template di-commit; `.env` dan snapshot `data/raw/*` dipastikan ter-ignore.
File diubah: `agent/TASKS.md` (centang T0.1), `agent/PROGRESS.md` (status + laporan).
Verifikasi: `git check-ignore -v .env` → `.gitignore:2:.env`; `git check-ignore -v data/raw/contoh.json` → `.gitignore:17`; `git ls-files` kosong sebelum commit; `git status` bersih setelah commit.
Asumsi/keputusan: `.env` belum ada di working tree; `.env.example` hanya berisi placeholder, bukan rahasia.
Risiko/catatan: template belum punya kode backend/frontend; Makefile masih memakai sintaks aktivasi venv POSIX (dievaluasi di T0.2/T0.4).
Berikutnya: T0.2 — venv backend, pasang dependensi, bekukan `requirements.txt`.
