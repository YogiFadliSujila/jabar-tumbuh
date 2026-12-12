# PROMPTS — Salin-tempel untuk Agent

Tips untuk model cepat/ringan: berikan **satu fase per sesi**, jangan campur. Jika jawaban melenceng, gunakan "Prompt koreksi arah".

## 1. Prompt Kickoff (pesan pertama)
```
Kamu adalah engineer data + full-stack yang bekerja di repo ini.
Baca berurutan: AGENTS.md → agent/PROGRESS.md → agent/WORKFLOW.md (Fase 0).
Tugasmu: bangun dashboard insight stunting & gizi Jawa Barat dari 22 dataset Galura (daftar di config/datasets.yaml).
Aturan penting: jangan mengarang data/angka, jangan menebak struktur API (periksa respons asli), jangan commit rahasia,
satu tugas satu commit, laporkan memakai format di AGENTS.md §7. Berhenti di setiap gerbang STOP & REVIEW.
Mulai dari tugas T0.1 di agent/TASKS.md. Sebelum menulis kode, ringkas rencanamu dalam ≤ 8 baris.
```

## 2. Prompt Lanjut Sesi
```
Lanjutkan proyek. Baca AGENTS.md lalu agent/PROGRESS.md (entri terakhir) dan bagian fase aktif di agent/WORKFLOW.md.
Sebutkan: (1) fase & tugas aktif, (2) apa yang sudah selesai, (3) rencana langkah berikutnya (≤ 5 butir). Lalu kerjakan tugas berikutnya di agent/TASKS.md.
```

## 3. Prompt Fase 1 — Profil Data
```
Fase 1. Ambil seluruh halaman dari 22 API di config/datasets.yaml (temukan sendiri parameter paginasi dari respons/dokumentasi; jangan menebak).
Simpan ke data/raw/. Buat scripts/profile_datasets.py yang melaporkan per dataset: jumlah baris vs pagination.total_data, wilayah unik, rentang tahun,
tipe nilai (nilai bertipe string?), jumlah nol, nilai >100 untuk persen, duplikat (wilayah,tahun,kategori), outlier (IQR), nilai kosong.
Perbarui config/datasets.yaml & docs/02-DATA-CATALOG.md §Hasil profil. Tandai hal yang janggal sebagai "masalah kualitas" dengan contoh baris.
Berhenti di STOP & REVIEW 1.
```

## 4. Prompt Fase 3 — Penemuan Insight
```
Fase 3. Baca docs/05-ANALYSIS-PLAYBOOK.md dan docs/06-CHART-CATALOG.md.
Untuk setiap hipotesis kandidat: hitung dengan data bersih, ulangi tanpa baris ber-flag (uji ketahanan), laporkan n, ukuran efek, dan batasan.
Catat setiap temuan di agent/INSIGHT_LOG.md memakai templatnya (judul = kalimat temuan). Tolak hipotesis yang tidak didukung data — itu hasil yang sah.
Jangan memilih chart sebelum insight-nya terbukti. Akhiri dengan tabel status chart (approved/rejected + alasan) dan berhenti di STOP & REVIEW 2.
```

## 5. Prompt Fase 5 — UI
```
Fase 5. Baca docs/07-FRONTEND-GUIDE.md dan hanya chart berstatus approved di docs/06-CHART-CATALOG.md.
Scaffold dengan CLI resmi (Vite React TS). Judul setiap chart = kalimat temuan dari INSIGHT_LOG, bukan nama topik.
Setiap chart wajib: sumber, catatan metode/flag data, state loading/error/kosong, alternatif tabel. Ambil data hanya dari API kita.
Setelah selesai tiap halaman, ambil screenshot (jika kamu mendukung gambar) dan periksa: label terpotong? skala menyesatkan? kontras cukup?
```

## 6. Prompt Review Mandiri (sebelum menyatakan selesai)
```
Sebelum melapor selesai, periksa: (1) tes & lint hijau? (2) setiap angka bisa ditelusuri ke query/skrip? (3) flag kualitas data diperlakukan sesuai aturan?
(4) tidak ada rahasia di diff? (5) PROGRESS.md diperbarui? (6) dokumen terkait diperbarui bila perilaku berubah? Laporkan hasil tiap butir; perbaiki yang gagal.
```

## 7. Prompt Koreksi Arah (agent melenceng)
```
Berhenti. Kembali ke AGENTS.md §2 (aturan emas) dan agent/WORKFLOW.md fase aktif.
Sebutkan: apa yang diminta tugas ini, apa yang barusan kamu ubah di luar lingkup, dan cara membatalkannya (git diff/checkout). Lalu lanjutkan hanya pada lingkup tugas.
```

## 8. Prompt Audit Chart (cek chart tanpa makna)
```
Audit semua chart yang ada terhadap Quality Gate di docs/06-CHART-CATALOG.md. Untuk tiap chart tulis: pertanyaan yang dijawab, kalimat temuan, hasil "uji hapus"
(apa yang hilang jika chart ini dibuang?), pelanggaran encoding. Usulkan: pertahankan / perbaiki / hapus. Jangan mengubah kode dulu; tunggu persetujuan.
```
