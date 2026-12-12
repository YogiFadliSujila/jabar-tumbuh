# 08 — Deployment (Supabase · Render · Vercel)

Urutan: **Supabase → Render → Vercel → sambungkan CORS → sync pertama → smoke test**. Manusia membuat akun/proyek & menyimpan kredensial; agent hanya menyiapkan konfigurasi dan perintah.

> Batasan paket gratis (tidur saat idle, jeda proyek, kuota) berubah dari waktu ke waktu. Cek dokumentasi resmi masing-masing sebelum mengandalkannya, dan tulis hasil pengecekan di README.

## 1. Supabase (DB)
1. Buat proyek; catat password DB (simpan di password manager).
2. Jalankan migrasi dari `supabase/migrations/` (SQL editor atau Supabase CLI). Verifikasi tabel & RLS aktif.
3. Ambil connection string; pilih direct/pooler sesuai kebutuhan Render (cek IPv4/IPv6). Isi `DATABASE_URL` di Render — **jangan** di repo.
4. Jangan pernah menaruh kunci `service_role` di frontend atau repo.

## 2. Render (API)
1. Hubungkan repo GitHub; gunakan `render.yaml` (Blueprint) atau buat Web Service manual dengan: root `backend`, build `pip install -r requirements.txt`, start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, health check `/health`.
2. Set env: `APP_ENV=production`, `DATABASE_URL`, `CORS_ALLOW_ORIGINS` (domain Vercel, tanpa garis miring akhir), `ADMIN_TOKEN` (acak panjang), `CACHE_BACKEND` (+ `REDIS_URL` bila redis).
3. Pastikan `PYTHON_VERSION` sama dengan lokal.
4. Setelah live: buka `/health` dan `/docs`.

## 3. Vercel (Frontend)
1. Impor repo; **Root Directory = `frontend`**; framework Vite; build `npm run build`; output `dist`.
2. Env: `VITE_API_BASE_URL=https://<layanan-render>.onrender.com`.
3. `vercel.json` sudah memuat rewrite SPA.
4. Perbarui `CORS_ALLOW_ORIGINS` di Render dengan domain produksi (dan domain preview bila diperlukan).

## 4. Sinkronisasi pertama
`POST /api/v1/admin/sync?dataset=all` dengan header `X-Admin-Token`, atau jalankan `make sync` dari mesin lokal yang menunjuk `DATABASE_URL` produksi. Periksa `meta/last-sync` dan jumlah baris per dataset.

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
- Sinkronisasi terjadwal (opsional): GitHub Actions `schedule` memanggil endpoint admin (simpan token di GitHub Secrets).
- Pemantauan: log Render, health check; catat kegagalan sync di `meta.sync_run`.
