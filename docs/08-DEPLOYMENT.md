# 08 — Deployment (Supabase · Render · Vercel)

Urutan: **Supabase → Render → Vercel → sambungkan CORS → sync pertama → smoke test**. Manusia membuat akun/proyek & menyimpan kredensial; agent hanya menyiapkan konfigurasi dan perintah.

> Batasan paket gratis (tidur saat idle, jeda proyek, kuota) berubah dari waktu ke waktu. Cek dokumentasi resmi masing-masing sebelum mengandalkannya, dan tulis hasil pengecekan di README.

## 1. Supabase (DB)
1. Buat proyek; catat password DB (simpan di password manager).
2. Jalankan migrasi: `make migrate` (atau `python scripts/apply_migrations.py`) dari mesin lokal dengan `DATABASE_URL` Supabase. Runner mencatat file di `meta.schema_migration`. Alternatif: SQL editor dengan urutan `0001`→`0002`→`0003`→`0004`. Verifikasi tabel & RLS aktif.
   - Sebelum migrasi produksi: dump `meta`/`core`/`mart` (contoh `backups/pre_3b_*.dump`, di-gitignore), uji migrasi di DB dev, lalu terapkan. `0004` hanya melonggarkan `grp`; pengetatan direncanakan di `0005`.
3. Ambil connection string; pilih direct/pooler sesuai kebutuhan Render (cek IPv4/IPv6). Isi `DATABASE_URL` di Render — **jangan** di repo. Pooler transaksi Supabase (port `6543`) didukung: `get_engine` mendeteksi port itu dan menonaktifkan prepared statement psycopg (`prepare_threshold=None`), karena pooler transaksi tidak mempertahankan prepared statement antar-klien.
4. Jangan pernah menaruh kunci `service_role` di frontend atau repo.

## 2. Render (API)
1. Hubungkan repo GitHub; gunakan `render.yaml` (Blueprint) atau buat Web Service manual dengan: root `backend`, build `pip install -r requirements.txt`, start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, health check `/health`.
2. Set env: `APP_ENV=production`, `DATABASE_URL`, `CORS_ALLOW_ORIGINS` (domain Vercel, tanpa garis miring akhir), `CACHE_BACKEND` (+ `REDIS_URL` bila redis), `SYNC_ENABLED=false`. Jangan set kredensial/URL Galura di Render — build hanya `requirements.txt`, tanpa `curl_cffi` (ADR-008).
3. Pastikan `PYTHON_VERSION` sama dengan lokal.
4. Setelah live: buka `/health` dan `/docs`.

## 3. Vercel (Frontend)
1. Impor repo; **Root Directory = `frontend`**; framework Vite; build `npm run build`; output `dist`.
2. Env: `VITE_API_BASE_URL=https://<layanan-render>.onrender.com`.
3. `vercel.json` sudah memuat rewrite SPA.
4. Environment Vercel:
   - **Production:** `VITE_API_BASE_URL=https://jabar-tumbuh.onrender.com`; `VITE_ENABLE_THEME_ROUTES=false` sampai halaman tema disetujui.
   - **Preview:** `VITE_ENABLE_THEME_ROUTES=true`; `VITE_API_BASE_URL=https://jabar-tumbuh.onrender.com` bila CORS backend sudah memuat regex preview. Jika belum, biarkan kosong: `vercel.json` meneruskan `/api/v1/*` ke Render melalui rewrite same-origin (tanpa CORS browser).
5. Render CORS: `CORS_ALLOW_ORIGINS` berisi domain produksi; `CORS_ALLOW_ORIGIN_REGEX` berisi regex preview **ber-scope akun**, bukan wildcard `*.vercel.app`:
   `^https://jabar-tumbuh-[a-z0-9-]+-yogis-projects-b1fa4244\.vercel\.app$`.
   Jika slug akun/tim Vercel berbeda, sesuaikan regex; jangan memakai wildcard umum.

## 4. Sinkronisasi pertama (di luar Render)
Di mesin lokal/CI: `make setup-dev`, isi `DATABASE_URL` produksi, lalu `make sync`. Jangan memanggil endpoint admin di Render (nonaktif). Periksa `meta/last-sync` dan jumlah baris per dataset. Fetch dari Render dilarang karena Cloudflare + kebijakan operasional (ADR-008).

## 5. Smoke test produksi (centang semua)
- [ ] `/health` 200 · `/docs` terbuka
- [ ] `meta/datasets` mengembalikan 22 indikator
- [ ] Satu endpoint per kelompok mengembalikan data nyata
- [ ] Frontend memuat tanpa galat konsol; tidak ada panggilan ke domain Galura dari browser
- [ ] CORS benar (tidak ada galat CORS)
- [ ] Peta tampil; chart punya sumber & catatan
- [ ] Permintaan kedua lebih cepat (cache hit terlihat di `meta.cache`)
- [ ] Halaman Metodologi menampilkan tanggal sinkronisasi terakhir

## 6. Operasional
- Rilis: merge ke `main` → deploy otomatis. Gunakan branch + PR; Vercel membuat preview.
- Rollback: Render/Vercel mendukung deploy ulang versi sebelumnya; migrasi DB bersifat maju-saja → rancang migrasi yang aman.
- Sinkronisasi terjadwal (opsional): GitHub Actions `schedule` menjalankan CLI sync (bukan endpoint Render) dengan `DATABASE_URL` di GitHub Secrets; pasang `requirements-dev.txt` di runner.
- Pemantauan: log Render, health check; catat kegagalan sync di `meta.sync_run`.
