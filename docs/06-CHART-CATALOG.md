# 06 — Katalog Chart & Quality Gate

Kandidat di bawah adalah **hipotesis**, bukan keputusan. Status awal semuanya `candidate`. Chart baru diizinkan masuk UI setelah (1) insight pendukungnya `validated` di `agent/INSIGHT_LOG.md`, dan (2) lolos Quality Gate. Agent boleh menambah kandidat baru bila eksplorasi menemukan pola lain.

## Quality Gate (semua harus "ya")
1. **Pertanyaan:** chart menjawab satu pertanyaan yang bisa dirumuskan dalam satu kalimat?
2. **Temuan:** judul = kalimat temuan (bukan nama topik) dan didukung `INS-xxx`?
3. **Uji hapus:** jika chart dibuang, apakah pembaca kehilangan informasi/keputusan yang tak ada di chart lain? (jika tidak → buang)
4. **Normalisasi:** perbandingan antar wilayah memakai persen/rasio, bukan hitungan mentah?
5. **Encoding tepat:** jenis chart cocok dengan tipe data (lihat pohon keputusan).
6. **Kejujuran:** sumbu mulai di nol untuk bar; tanpa sumbu ganda yang menyesatkan; skala warna dengan titik tengah hanya bila bermakna; n & periode tampil.
7. **Kualitas data:** flag ditampilkan (penanda/catatan), tidak disembunyikan.
8. **Keterbacaan:** ≤ ~12 seri tanpa sorotan; label tidak tumpang-tindih; ada alternatif tabel; kontras & ramah buta warna.
9. **Tidak redundan:** bukan duplikat chart lain dengan pesan sama.
10. **Dapat ditindaklanjuti:** ada "lalu apa?" (prioritas, perhatian, hipotesis tindak lanjut).

## Pohon keputusan jenis chart
- Tren 1–3 seri → garis (+pita IQR bila median). Banyak wilayah → *small multiples* atau sorot beberapa (jangan spaghetti 27 garis).
- Perbandingan antar wilayah, satu waktu → bar horizontal terurut; dengan awal vs akhir → dumbbell/slope.
- Spasial → koroplet **hanya untuk rasio/persen**; sertakan daftar peringkat.
- Hubungan dua variabel → scatter (+garis tren, label titik penting, n, rho).
- Wilayah × tahun → heatmap (untuk kualitas data/volatilitas).
- Komposisi/alur bertahap (K1→K4→K6) → bar bertahap/funnel/slope; hindari pie bila > 3–4 bagian.
- Profil multi-indikator per klaster → radar kecil atau heatmap z-score (heatmap lebih jujur).
- Sebaran → boxplot/violin per tahun.

## Daftar tolak (jangan dibuat)
Pie/donut banyak irisan · 3D · gauge/speedometer · koroplet hitungan mentah · garis untuk 2 titik waktu saja · sumbu-y ganda tanpa alasan kuat · word cloud · heatmap korelasi semua indikator tanpa penyaringan/uji · chart kolom ID/kode · grafik "semua dataset" tanpa pertanyaan · animasi dekoratif.

## Kandidat (hipotesis untuk diuji di Fase 3)
| ID | Pertanyaan | Chart | Data | Hipotesis yang diuji | Status |
|---|---|---|---|---|---|
| C01 | Bagaimana tren stunting provinsi & seberapa stabil? | Garis median + pita IQR; versi berbobot | stunting_pct (+ penyebut) | tren turun? volatilitas tinggi? | candidate |
| C02 | Di mana stunting tinggi tahun X? | Koroplet + peringkat | stunting_pct | pola spasial/klaster tetangga | candidate |
| C03 | Siapa membaik/memburuk paling banyak? | Dumbbell/slope awal→akhir | stunting_pct | ada kelompok yang memburuk | candidate |
| C04 | Apakah kesenjangan antarwilayah menyempit? | Garis CV/Gini/P90÷P10 per tahun | stunting_pct | σ-konvergensi | candidate |
| C05 | Apakah daerah tinggi turun lebih cepat? | Scatter level awal vs perubahan | stunting_pct | β-konvergensi vs regresi-ke-rata-rata | candidate |
| C06 | Seberapa andal data stunting? | Heatmap wilayah×tahun (nol, lonjakan, outlier) | stunting_pct + flag | proporsi sel meragukan | candidate |
| C07 | Konsistensi angka resmi vs hitung-ulang | Scatter 45° resmi vs hitung-ulang | stunting_pct, stunting_count, balita_ditimbang | selisih sistematis di wilayah tertentu | candidate |
| C08 | Prioritas: tingkat tinggi atau beban besar? | Bubble: x=persen, y=jumlah, ukuran=populasi proxy | stunting_pct, stunting_count | wilayah populous dengan tingkat sedang punya beban terbesar | candidate |
| C09 | Tipe wilayah seperti apa yang ada? | Peta tipologi + heatmap z-score profil klaster | banyak indikator (irisan tahun) | 3–5 tipologi stabil | candidate |
| C10 | Sanitasi vs stunting | Scatter + rho + CI (per tahun & panel) | sanitasi_layak_pct, stunting_pct | asosiasi negatif | candidate |
| C11 | ASI eksklusif/IMD/BBLR vs stunting | Scatter berfaset | asi_eksklusif_pct, imd_pct, bblr_pct | arah & kekuatan | candidate |
| C12 | Segitiga sanitasi–diare–stunting | Scatter berfaset / matriks kecil | diare per 1.000, sanitasi, stunting | diare memediasi? (hanya asosiasi) | candidate |
| C13 | Indikator mana yang paling terkait stunting (terkontrol tahun)? | Bar rho terurut + CI (tanpa matriks penuh) | semua determinan | peringkat kekuatan asosiasi | candidate |
| C14 | Apakah determinan tahun t−1 mendahului stunting t? | Garis/scatter berlag | determinan, stunting | korelasi berlag > serentak? | candidate |
| C15 | Di mana layanan ibu hamil "bocor"? | Slope/bar K1→K4(→K6) per wilayah | anc_visit_pct | selisih K1−K4 besar di wilayah tertentu; catat >100% | candidate (2022–2024) |
| C16 | Cakupan tablet Fe per jenis | Bar terurut/dumbbell antar-jenis | tablet_fe_by_type, ibu_hamil_count | kesenjangan antar-jenis tablet | candidate (2013–2018) |
| C17 | Persalinan fasyankes vs BBLR/komplikasi | Scatter | persalinan_fasyankes_pct, bblr_pct, komplikasi | asosiasi | candidate |
| C18 | Seberapa aktif posyandu? | Bar % aktif + hubungannya ke stunting | posyandu_aktif/posyandu | % aktif rendah berasosiasi dengan stunting tinggi? | candidate |
| C19 | Kapasitas sebanding beban? | Kuadran: beban (x) vs kapasitas per 10rb balita (y) | puskesmas/posyandu/nakes, balita | wilayah beban tinggi–kapasitas rendah | candidate |
| C20 | Apakah 2020–2021 mengganggu layanan? | Garis berfaset + anotasi periode | anc_visit_pct, balita_ditimbang, asi | penurunan 2020–2021 terlihat? | candidate |
| C21 | Daftar prioritas komposit | Tabel peringkat + uji sensitivitas bobot | indikator terpilih | peringkat stabil terhadap bobot? | candidate |
| C22 | Ringkasan insight | Kartu insight (bukan chart) | mart.insight | — | candidate |

Tambahkan kandidat baru di bawah tabel ini dengan format sama. Jika sebuah kandidat gagal, **jangan dihapus**: ubah status ke `rejected` + alasan (itu pengetahuan juga).

**Catatan ketersediaan (2026-12-12, `notebooks/availability_matrix.md`):**
- C15 hanya boleh memakai **2022–2024** karena K1+K4+K6 lengkap per wilayah hanya pada tahun itu; 2025 tidak punya K4, 2019–2021 tidak punya K6. Nilai >100% wajib memakai flag `over_100_target_estimate`.
- C16 hanya boleh membandingkan FE1 vs FE3 pada **2013–2018** (keduanya lengkap 27 wilayah); 2005–2012 hanya 25–26 wilayah, FE1 berhenti 2018. Unit mengikuti config (`orang`), bukan kolom `satuan` API.

## Spesifikasi chart (isi saat `approved`)
```
ID: C0x                Status: approved | rejected
Insight terkait: INS-xxx
Judul (kalimat temuan): …
Subjudul (metode, n, periode): …
Endpoint: /api/v1/…
Encoding: x=…, y=…, warna=…, ukuran=…
Penanda flag: …
Catatan/batasan tampil di UI: …
Alternatif tabel: ya
Hasil Quality Gate: 1✓ 2✓ … 10✓
```
