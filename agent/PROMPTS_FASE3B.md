# PROMPTS — Fase 3b: Dashboard + 5 Halaman Tema

Letakkan file ini di `agent/PROMPTS_FASE3B.md` dan `10-INFORMATION-ARCHITECTURE.md` di `docs/`. Jalankan **berurutan**, satu prompt per sesi. Pada setiap STOP, Anda memeriksa hasilnya.

## P1 — Audit & usulan per halaman (tanpa ubah kode)
```
Fase 3b TAHAP 1 — audit & usulan. JANGAN ubah kode.
Baca: AGENTS.md, agent/PROGRESS.md, docs/10-INFORMATION-ARCHITECTURE.md, docs/05-ANALYSIS-PLAYBOOK.md, docs/06-CHART-CATALOG.md, agent/INSIGHT_LOG.md.
Tujuan: situs produksi (https://jabar-tumbuh.vercel.app/) akan punya Dashboard + 5 halaman tema + Metodologi sesuai docs/10.
1. Audit chart yang sudah ada: halaman, ID katalog, endpoint, insight terkait; tandai pelanggar Quality Gate.
2. Matriks ketersediaan 22 indikator × tahun setelah flag (0 stunting = tidak tersedia, bad_denominator, over_100_*). Tentukan irisan tahun lintas-dataset.
3. Selaraskan group di config/datasets.yaml dengan 5 tema di docs/10 (mis. #22 masuk Layanan dan Pemantauan).
4. Untuk tiap slot G/M/B/S/L di docs/10: uji kelayakan dengan data (n, metode, uji ketahanan tanpa baris ber-flag). Slot "jika valid" yang tidak valid → rejected + alasan. Catat di INSIGHT_LOG (hasil nihil tetap dicatat).
5. Keluaran: tabel per halaman — ID | pertanyaan | tingkat (Inti/Konteks/Kualitas) | kalimat temuan (angka dari data) | indikator (termasuk turunan baru) | jenis chart | n & periode | batasan | implikasi kebijakan (1 kalimat, bahasa asosiasi) | hasil Quality Gate | status (approved/rejected). Patuhi batas 5–8 chart per halaman, ≥2 Inti, ≤4 Konteks.
6. Usulan Dashboard: pilih 6–8 chart promosi dengan skor (bukti, cakupan, relevansi, non-redundan), maks. 2 per tema.
Aturan: jangan mengarang angka; bandingkan wilayah hanya dengan persen/rasio; patuhi catatan ToS (non-komersial, atribusi, tanpa unduh CSV).
Berhenti setelah tabel: STOP & REVIEW.
```

## P2 — Fondasi: rute, layout, komponen, indikator turunan
```
Fase 3b TAHAP 2 — fondasi. Kerjakan di branch baru; jangan commit ke main.
Baca docs/10 §1, §5, §6 dan docs/07.
1) Daftarkan indikator turunan yang disetujui di P1 sebagai indikator biasa (migrasi baru, mis. 0004_views_derived.sql) dengan flag yang merambat (bad_denominator, suspect_zero, over_100_*), plus tes.
2) Pastikan endpoint generik (/indicators/{key}/map|trend|summary, /analytics/correlation) melayani indikator turunan. Tambah endpoint khusus hanya untuk chart yang benar-benar butuh (cascade, kuadran), dengan skema Pydantic + cache (kunci memuat data_version) + tes kontrak.
3) Frontend: rute & navigasi 7 halaman, filter global di URL, layout halaman tema (docs/10 §6), komponen: InsightChart, IndicatorMapRank, TrendBand, ChangeDumbbell, RelationScatter, HeatmapRegionYear, QuadrantChart, CascadeChart. Kalimat temuan Konteks dibangkitkan dari meta API.
4) Setiap komponen: state loading/error/kosong, tabel alternatif, penanda flag, tes dasar.
Selesai bila make lint && make test hijau dan preview Vercel menampilkan kerangka 7 halaman. Laporkan dan berhenti.
```

## P3 — Implementasi satu halaman (ulangi untuk tiap halaman)
```
Fase 3b TAHAP 3 — implementasikan HANYA halaman: [Status Gizi | Ibu Hamil dan Persalinan | Bayi dan Pemberian ASI | Sanitasi dan Infeksi | Layanan dan Pemantauan], dengan chart berstatus approved di tabel P1.
Branch/PR per halaman. Gunakan komponen dari P2; jangan membuat komponen baru bila yang ada cukup.
Per chart: judul = kalimat temuan (Inti: dari INSIGHT_LOG; Konteks: dari API), subjudul (metode, n, periode), sumber, catatan flag, tabel alternatif.
Verifikasi sebelum lapor: lint+test hijau; tiap angka di UI cocok dengan query DB; screenshot 360 px & 1280 px (jika bisa) → cek label terpotong, skala menyesatkan, kontras; perbarui 06-CHART-CATALOG.md, INSIGHT_LOG.md, PROGRESS.md.
Berhenti setelah satu halaman; tunggu persetujuan sebelum merge ke main.
```

## P4 — Dashboard (setelah ≥3 halaman tema selesai)
```
Fase 3b TAHAP 4 — Dashboard. Susun HANYA dari chart yang sudah ada di halaman tema (komponen & endpoint sama), sesuai skor promosi di P1 (6–8 chart, maks. 2 per tema).
Tambahkan: strip KPI (dengan tahun & status data), kartu insight 3–6 dari mart.insight (status validated), ringkasan kualitas data → /metodologi, tautan "Lihat detail →" ke halaman tema.
Tidak boleh ada chart yang hanya ada di Dashboard. Verifikasi seperti P3.
```

## P5 — Halaman Metodologi & QA lintas halaman
```
Fase 3b TAHAP 5. (a) Halaman /metodologi: sumber (tautan dataset), definisi indikator turunan, aturan flag (0 = tidak tersedia; dua jenis >100 %; penyebut janggal), keterbatasan (data administratif, asosiasi ≠ sebab-akibat, n=27), atribusi & catatan ToS, tanggal sinkronisasi terakhir.
(b) Audit semua chart terhadap Quality Gate dengan format: pertanyaan | kalimat temuan | hasil "uji hapus" | pelanggaran encoding | usulan (pertahankan/perbaiki/hapus). Jangan ubah kode sebelum saya setujui.
(c) Cek performa (ukuran bundel per rute, waktu respons API cache-hit) dan aksesibilitas dasar; laporkan angkanya.
```

## Koreksi arah (bila agent melenceng)
```
Berhenti. Kembali ke AGENTS.md §2 dan docs/10. Sebutkan: lingkup tahap ini, apa yang kamu ubah di luar lingkup, dan cara membatalkannya. Lanjutkan hanya dalam lingkup.
```
