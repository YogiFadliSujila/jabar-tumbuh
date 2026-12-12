# 05 — Playbook Analisis: dari Data ke Insight

Tujuan: agent **menemukan** insight lewat eksplorasi mendalam, baru memilih chart. Urutan wajib: **Pertanyaan → Hipotesis → Uji → Bukti → Chart**. Bukan sebaliknya.

## Definisi "insight"
Sebuah insight adalah pernyataan yang memenuhi semuanya:
1. **Spesifik & terukur** (mengandung angka/arah/wilayah/periode).
2. **Tidak sepele** — bukan hal yang sudah jelas dari tabel (mis. "Kota Bandung lebih padat").
3. **Tahan uji** — bertahan setelah data ber-flag dikeluarkan dan metode alternatif dicoba.
4. **Relevan keputusan** — ada pihak yang bisa bertindak/memprioritaskan karenanya.
5. **Jujur** — menyebut n, metode, batasan.
Pernyataan yang gagal salah satunya = bukan insight (boleh menjadi catatan metodologi).

## Protokol eksplorasi (kerjakan berurutan)
**A. Kenali data** (Fase 1) — profil tiap dataset; peta ketersediaan indikator × tahun × wilayah; daftar masalah kualitas.
**B. Bangun indikator turunan** — rasio/per-1.000/persen sesuai `02-DATA-CATALOG.md`. Normalisasi sebelum membandingkan.
**C. Eksplorasi univariat** — distribusi per tahun (median, IQR, ekor), outlier, perubahan antartahun.
**D. Eksplorasi waktu** — tren provinsi (median & berbobot), perubahan titik-patah, volatilitas per wilayah, efek 2020–2021.
**E. Eksplorasi antarwilayah** — peringkat & stabilitasnya, ketimpangan (rentang, CV, Gini, P90/P10), konvergensi, klaster.
**F. Eksplorasi hubungan** — korelasi pasangan indikator (outcome × determinan), lag waktu, kontrol sederhana (mis. fixed effects/within-region).
**G. Eksplorasi layanan & kapasitas** — kebocoran K1→K4→K6, cakupan Fe, beban vs kapasitas.
**H. Sintesis** — tipologi wilayah, daftar prioritas dengan analisis sensitivitas.
Setelah tiap langkah: catat temuan (termasuk **hasil nihil**) di `agent/INSIGHT_LOG.md`.

## Perangkat statistik (pilih yang sesuai, jelaskan alasannya)
| Pertanyaan | Metode | Catatan kehati-hatian |
|---|---|---|
| Tren | median per tahun + pita IQR; kemiringan Theil–Sen / Mann–Kendall | data administratif volatil; jangan memakai garis lurus pada 2–3 titik |
| Perubahan wilayah | selisih awal→akhir (poin persen) + peringkat | pilih periode dengan data lengkap; sebut tahun |
| Ketimpangan | rentang, CV, Gini, rasio P90/P10 per tahun | n=27; Gini pada n kecil bias—laporkan beberapa ukuran |
| Konvergensi-β | regresi `perubahan ~ level awal` (+CI bootstrap) | regresi-ke-rata-rata dapat meniru konvergensi pada data berisik |
| Hubungan | Spearman (n kecil, tak normal) + CI bootstrap | **ekologis**: bukan sebab-akibat; periksa pengaruh outlier |
| Panel | within-region (selisih/fixed effects), korelasi dengan lag 1–2 tahun | hanya bila tahun tumpang-tindih cukup |
| Klaster | standarisasi (z-score) → k-means/hierarki; pilih k dengan silhouette + keterbacaan | stabilitas: ulangi dengan seed/metode lain |
| Outlier | IQR / robust z (MAD) | jangan hapus; beri flag |
| Konsistensi | resmi vs hitung-ulang (scatter 45°, selisih) | selisih besar = temuan kualitas data |
| Prioritas | indeks komposit transparan | wajib uji sensitivitas bobot (stabilitas peringkat) |
Banyak uji → risiko temuan kebetulan. Tentukan hipotesis **sebelum** melihat hasil; laporkan jumlah uji; hindari "memancing" korelasi.

## Uji ketahanan wajib sebelum status `validated`
1. Ulangi tanpa baris ber-flag. 2. Ulangi tanpa outlier ekstrem. 3. Ulangi pada sub-periode. 4. Bandingkan metode alternatif (mis. Pearson vs Spearman). 5. Periksa arah efek konsisten. Jika hasil berbalik → turunkan `confidence` atau `rejected`.

## Aturan interpretasi
- Bedakan **tingkat** (persen) dan **beban** (jumlah). Kebijakan prioritas dapat berbeda.
- Hindari kesimpulan individu dari data wilayah (kekeliruan ekologis).
- Data administratif ≠ prevalensi survei; sebutkan itu bila relevan.
- Nilai >100 % dan nol mencurigakan: tampilkan sebagai masalah kualitas, bukan angka valid.
- Jangan menyebut "penyebab" kecuali desain mendukung; pakai "berasosiasi dengan".
- Selalu sebut n dan periode di setiap pernyataan angka.

## Cara menulis kalimat temuan
Buruk: "Grafik stunting per kabupaten." Baik: "Antara 2019 dan 2024 kesenjangan stunting antarwilayah menyempit (CV 0,62 → 0,41), tetapi tiga daerah justru memburuk." *(Contoh format; angka hanya ilustrasi — harus dihitung dari data.)*

## Keluaran Fase 3
- `agent/INSIGHT_LOG.md` terisi (validated/rejected).
- Tabel status di `docs/06-CHART-CATALOG.md` diperbarui.
- Kode analitik dapat dijalankan ulang di `backend/app/analytics/` + hasil di `mart.*`.
- Notebook eksplorasi di `notebooks/` (bukan syarat produksi, tetapi jejak audit).
