# 00 — Project Brief

## Tujuan
Dashboard web interaktif yang mengubah 22 dataset stunting & gizi Jawa Barat (Galura Jabar) menjadi **insight yang dapat ditindaklanjuti**: di mana masalahnya, apakah membaik, mengapa mungkin terjadi, dan daerah mana yang perlu perhatian.

## Pertanyaan inti yang harus terjawab
1. Bagaimana tren stunting Jawa Barat dan seberapa andal datanya?
2. Daerah mana yang tertinggal / membaik paling cepat; apakah kesenjangan antardaerah menyempit?
3. Daerah mana yang **bebannya besar** (jumlah balita) vs **tingkatnya tinggi** (persen)? (prioritas berbeda)
4. Faktor mana (sanitasi, ASI, BBLR, layanan ibu hamil, infeksi diare) yang paling berasosiasi dengan stunting?
5. Apakah kapasitas layanan (puskesmas, posyandu aktif, tenaga gizi/bidan) sebanding dengan beban?
6. Di mana layanan ibu & bayi "bocor" (K1→K4→K6, tablet Fe, persalinan fasyankes)?
7. Apakah ada guncangan (mis. 2020–2021) yang terlihat di data layanan?

## Pengguna
Mahasiswa/peneliti, analis kebijakan, pemangku kepentingan kesehatan daerah. Bahasa: Indonesia. Tidak perlu login (data publik, baca-saja).

## Prinsip produk
- **Insight-first:** chart ada karena ada temuan; judul chart = kalimat temuan.
- **Jujur terhadap data:** tampilkan ketidakpastian & masalah kualitas, jangan menyembunyikannya.
- **Dapat ditelusuri:** setiap angka punya sumber, metode, dan tanggal sinkronisasi.
- **Ringan & cepat:** data tahunan → pra-hitung dan cache agresif.

## Di luar ruang lingkup (non-goals)
- Data tingkat individu / kecamatan / desa; prediksi klinis; rekomendasi medis.
- Autentikasi pengguna, input data oleh pengguna.
- Memanggil API Galura dari browser.

## Kriteria sukses
- 22 dataset tersinkron, teruji, terdokumentasi kualitasnya.
- ≥ 10 insight tervalidasi dengan bukti di `agent/INSIGHT_LOG.md`.
- Semua chart lolos Quality Gate; tidak ada chart "dekoratif".
- Deploy publik (Vercel + Render + Supabase) dengan smoke test lulus.
- Halaman "Metodologi & Kualitas Data" menjelaskan sumber, definisi, keterbatasan.

## Ketentuan tambahan (isi/aktifkan bila proyek juga dikumpulkan sebagai tugas kuliah)
- [ ] Bila diwajibkan ≥ 2 DBMS dengan engine berbeda: Postgres (Supabase) + Redis sebagai cache (`CACHE_BACKEND=redis`) — pastikan peran Redis nyata (bukan formalitas) dan terdokumentasi.
- [ ] Sitasi sumber data primer (tautan dataset Galura di `config/datasets.yaml`) di README dan UI.
- [ ] Skrip DDL/seed ada di repo (`supabase/migrations/`) agar struktur database dapat direplikasi.
- [ ] Kode lengkap + instruksi menjalankan ulang (`README.md`, `Makefile`).
