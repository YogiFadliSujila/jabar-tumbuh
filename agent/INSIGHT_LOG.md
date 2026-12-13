# INSIGHT LOG — Daftar Temuan Bernilai
Satu entri per temuan. **Judul adalah kalimat temuan** (bukan "Grafik stunting per tahun"). Status: `candidate` → `validated` | `rejected`.
Temuan yang `validated` dimasukkan ke `mart.insight` oleh modul `analytics/`.
Bukti angka: `notebooks/eda_phase3.md`, `notebooks/eda_robustness.md`, skrip `scripts/eda_phase3.py`, `scripts/eda_robustness.py`. Data: DB hasil sync 2026-12-12; 27 kab/kota; stunting resmi `stunting_pct`.

## Entri
### INS-001 — Median stunting turun 4,02 poin persen (2019→2024), tetapi tidak seragam
- Status: validated
- Pertanyaan: Bagaimana tren stunting Jawa Barat?
- Data/indikator: `stunting_pct`, 2019–2024, 27 wilayah; baris `suspect_zero` dikeluarkan.
- Metode: median per tahun, IQR, rata-rata berbobot `balita_ditimbang_count` **dengan bobot tetap tahun dasar 2019**; perubahan 2019→2024.
- Hasil: median **7,60% → 3,58%** (−4,02 pp; n=27); rata-rata berbobot **bobot tetap 2019** **6,93% → 4,97%**; median 2014 10,43% → 2024 3,58% (−6,85 pp). **21/27 membaik, 6/27 memburuk**.
- Uji ketahanan: median dan berbobot searah; rentang 2014–2024 juga turun; tanpa baris ber-flag.
- Batasan: data administratif, bukan prevalensi survei; 2020 naik tajam (lihat INS-003); agregat wilayah.
- Implikasi/aksi: tren provinsi membaik, tetapi rata-rata menutupi kelompok yang memburuk.
- Chart terkait: C01, C03
- Referensi kode: `scripts/eda_phase3.py` (§Tren), `notebooks/eda_robustness.md`.

### INS-002 — Ketimpangan relatif antarkabupaten/kota melebar saat median turun
- Status: validated
- Pertanyaan: Apakah kesenjangan antardaerah menyempit?
- Data/indikator: `stunting_pct`, 2019 dan 2024, n=27.
- Metode: CV, Gini, rasio P90/P10 per tahun; median.
- Hasil: CV **0,525 → 0,744**; Gini **0,2675 → 0,3851**; P90/P10 **3,09 → 5,68**. Median turun 7,60%→3,58%.
- Uji ketahanan: ukuran alternatif (CV/Gini/P90/P10) searah; bukan akibat dua nol 2014 (tidak ada di 2024); tanpa flag.
- Batasan: n=27, Gini bias pada n kecil; nilai relatif, bukan absolut; data administratif.
- Implikasi/aksi: keberhasilan menurunkan median tidak otomatis menutup gap; daerah ekor atas perlu perhatian khusus.
- Chart terkait: C04
- Referensi kode: `scripts/eda_phase3.py` (§Tren/ketimpangan), `notebooks/eda_robustness.md`.

### INS-003 — Lonjakan stunting 2020 (+2,54 pp) sejalan dengan kenaikan jumlah kasus, bukan penurunan penimbangan
- Status: validated
- Pertanyaan: Apakah guncangan 2020 terlihat dan apa polanya?
- Data/indikator: `stunting_pct`, `stunting_count`, `balita_ditimbang_count`, 2019→2020, n=27.
- Metode: median perubahan per wilayah; korelasi Spearman perubahan count/pct dan weighed/pct.
- Hasil: median Δpct **+2,54 pp**, **19/27 memburuk**; median Δcount **+1.698**, naik 18/27; median Δbalita ditimbang **−23.738**, turun 24/27. rho Δcount–Δpct **0,80**; rho Δweighed–Δpct **0,08**. Tahun 2021 berbalik: median −2,11 pp.
- Uji ketahanan: pola count vs pct kuat; penurunan penyebut tidak menjelaskan kenaikan rate; 2021 reversal.
- Batasan: data administratif; tidak bisa menyimpulkan sebab (pandemi/kualitas laporan) tanpa bukti tambahan.
- Implikasi/aksi: 2020 perlu anotasi khusus di chart tren; jangan menafsirkan kenaikan sebagai prevalensi murni.
- Chart terkait: C20, C06
- Referensi kode: `scripts/eda_robustness.py` (§Guncangan 2020).

### INS-004 — Setelah patahan deret dikecualikan, 15 wilayah membaik dan 3 memburuk
- Status: validated
- Pertanyaan: Siapa membaik/memburuk paling banyak 2019→2024, tanpa artefak patahan deret?
- Data/indikator: `stunting_pct`, 2019 dan 2024, n=27; `series_break` dihitung dari `stunting_pct` + `balita_ditimbang_count`.
- Metode: selisih poin persen per wilayah; median perubahan; peringkat; wilayah dengan patahan dalam periode dikeluarkan dari judul dan daftar “terbaik/terburuk”, tetapi tetap ditampilkan dengan badge.
- Hasil: **12 peristiwa patahan di 9 wilayah**; 18 wilayah tanpa patahan. Median perubahan 18 wilayah **−2,09 pp**; **15 membaik, 3 memburuk**. Terbaik tanpa patahan: **Pangandaran −19,72 pp** (21,67→1,95), **Indramayu −12,90** (15,39→2,49), Kab. Tasikmalaya −5,86, Ciamis −4,81, Cianjur −4,10. Terburuk tanpa patahan: Kota Bandung +2,32 (6,53→8,85), Kota Cirebon +1,83 (11,21→13,04), Kab. Sukabumi +0,69 (8,29→8,98). Angka lama “6 memburuk/21 membaik” memasukkan Garut (+6,87; patahan 2022) dan Kota Tasikmalaya (+6,13; patahan 2020 & 2024), sehingga tidak dipakai untuk judul.
- Uji ketahanan: aturan `series_break` ≥50% dengan penyebut stabil ±10%; nilai tidak dihapus; judul dihitung ulang tanpa wilayah ber-patahan. Purwakarta 2022 (−61% count) tidak masuk flag karena penyebut +16,3%, di luar ±10%.
- Batasan: dua titik waktu; patahan bisa mencerminkan revisi/metode; flag diagnostik, bukan vonis error.
- Implikasi/aksi: gunakan daftar 18 wilayah untuk klaim “terbaik/terburuk”; validasi lapangan untuk wilayah ber-patahan (Bogor, Garut, Kota Tasikmalaya, Bandung, Bandung Barat, Kota Bogor, Kota Bekasi, Kota Sukabumi, Kota Cimahi).
- Chart terkait: C03 / G3
- Referensi kode: `backend/app/db/queries.py` (`_series_break_events`), `frontend/src/lib/seriesBreak.ts`, `scripts/eda_phase3.py` (§Perubahan).

### INS-005 — Tingkat dan beban stunting menunjuk daerah berbeda; hanya 3 wilayah masuk top-5 keduanya
- Status: validated
- Pertanyaan: Daerah mana yang perlu prioritas: tingkat tinggi atau beban besar?
- Data/indikator: `stunting_pct`, `stunting_count`, 2024.
- Metode: peringkat persen dan jumlah; irisan top-5.
- Hasil: Kota Tasikmalaya tertinggi **17,08%** tetapi 7.190 kasus; Garut **11,67%/21.806**; Bandung **8,87%/21.362**; Bogor terendah **1,91%** tetapi **7.722 kasus**. Top-5 tingkat ∩ beban: **Garut, Sukabumi, Tasikmalaya**. **Catatan patahan:** Kota Tasikmalaya (patahan 2024), Garut (2022), dan Bandung (2024) ber-`series_break`; Bogor 2024 (1,91%) adalah level sesudah patahan 2022→2023. Judul G4 memakai wilayah tanpa patahan tahun itu; angka ber-patahan tetap ditampilkan dengan badge.
- Uji ketahanan: memakai angka resmi 2024; tidak memakai hitungan mentah lintas wilayah untuk klaim risiko; wilayah ber-patahan dikecualikan dari judul tertinggi/terbesar.
- Batasan: `stunting_count` bergantung pada cakupan penimbangan; bukan populasi balita; patahan deret dapat menggeser level.
- Implikasi/aksi: kebijakan tingkat (prevalensi) dan beban (jumlah anak) perlu daftar prioritas terpisah; validasi wilayah ber-patahan sebelum klaim tren.
- Chart terkait: C08 / G4
- Referensi kode: `scripts/eda_robustness.py` (§Beban vs tingkat).

### INS-006 — Underweight dan stunting sejalan, tetapi G8 adalah konteks bukan determinan
- Status: validated (Konteks)
- Pertanyaan: Wilayah mana yang menyimpang dari pola underweight–stunting?
- Data/indikator: `mart.v_underweight_pct` vs `stunting_pct`, 2019-2024; 160 pasangan; cross-section 2024 n=27.
- Metode: Spearman pooled, within-region, two-way (wilayah+tahun); cluster bootstrap per wilayah 1.000 ulangan; regresi OLS cross-section 2024 + residual z.
- Hasil: pooled **rho 0,676**; within-region **0,307**; two-way **0,368** dengan 95% CI **[0,2049; 0,5343]** (efek sedang; **CI lebar 0,33**; n=160; 27 wilayah). Cross-section 2024: **4 wilayah |z residual| ≥1,5** — Garut **+2,34** dan Kota Tasikmalaya **+2,30** (stunting di atas pola), Kota Banjar **−1,74** dan Kota Cimahi **−1,55** (stunting di bawah pola).
- Uji ketahanan: konsisten di tiga pendekatan; CI bootstrap tidak mencakup 0; flag kualitas dikeluarkan; residual memakai OLS sederhana, bukan model kausal.
- Batasan: keduanya indikator kekurangan gizi dan memakai penyebut penimbangan yang sama; BB/U dan TB/U diukur pada anak yang sama; bukan determinan independen; residual ekstrem dapat mencerminkan cakupan/pengukuran.
- Implikasi/aksi: gunakan sebagai konteks validasi pengukuran, bukan klaim sebab-akibat atau prioritas gizi; jangan menampilkan G8 sebagai determinan.
- Chart terkait: G8 (Konteks), C13
- Referensi kode: `scripts/eda_robustness.py`, `frontend/src/components/RelationScatter.tsx`.

### INS-007 - Asosiasi BBLR dengan stunting hilang setelah kontrol wilayah dan tahun
- Status: candidate (menunggu bootstrap per wilayah selesai)
- Pertanyaan: Apakah BBLR berkaitan dengan stunting?
- Data/indikator: `bblr_pct` vs `stunting_pct`, 2019-2024; 154 pasangan.
- Metode: Spearman pooled/within-region/two-way; cross-section 2024; cluster bootstrap per wilayah 1.000 ulangan.
- Hasil: 2024 rho **0,425** (n=26); pooled 0,221; within-region **-0,142**; two-way **0,030** dengan 95% CI **[-0,1928; 0,2662]** (efek lemah; n=154; 27 wilayah); asosiasi tidak terdeteksi.
- Uji ketahanan: CI bootstrap mencakup 0; asosiasi cross-section tidak bertahan pada kontrol wilayah+tahun.
- Batasan: data ekologis; BBLR dan stunting berbagi faktor ibu/layanan; tidak boleh diklaim sebab-akibat.
- Implikasi/aksi: jangan menjadikan BBLR sebagai prediktor utama tanpa analisis lanjutan; tampilkan sebagai hipotesis bila dipakai.
- Chart terkait: C11 (rejected/limited), C13
- Referensi kode: `scripts/eda_robustness.py`.

### INS-008 - Tidak ada asosiasi sanitasi-stunting yang bertahan setelah kontrol tahun
- Status: candidate (menunggu bootstrap per wilayah selesai)
- Pertanyaan: Apakah sanitasi layak berkaitan dengan stunting?
- Data/indikator: `sanitasi_layak_pct` vs `stunting_pct`, 2019-2024; 293 pasangan.
- Metode: Spearman pooled/within-region/two-way; cluster bootstrap per wilayah 1.000 ulangan.
- Hasil: pooled **-0,248**; within-region **-0,337**; two-way **+0,068** dengan 95% CI **[-0,0852; 0,2075]** (efek lemah; n=293; 27 wilayah); asosiasi tidak terdeteksi. Cross-section 2024 rho **-0,167** (n=27).
- Uji ketahanan: CI bootstrap mencakup 0; sinyal negatif hilang saat tren tahun dikontrol.
- Batasan: agregat kab/kota; sanitasi "layak" menurut definisi administratif; ekologis.
- Implikasi/aksi: chart sanitasi–stunting cross-section berisiko menyesatkan; sajikan sebagai eksplorasi dengan catatan, atau tolak.
- Chart terkait: C10 (rejected)
- Referensi kode: `scripts/eda_robustness.py`.

### INS-009 - Cakupan ANC K4 dan persalinan fasyankes tidak berkorelasi robust dengan stunting
- Status: candidate (menunggu bootstrap per wilayah selesai)
- Pertanyaan: Apakah layanan ibu hamil berkaitan dengan stunting?
- Data/indikator: `anc_visit_pct` K4, `persalinan_fasyankes_pct` vs `stunting_pct`, 2019-2024.
- Metode: Spearman two-way (wilayah+tahun); cross-section 2024; cluster bootstrap per wilayah 1.000 ulangan.
- Hasil: ANC K4 two-way **-0,069** dengan 95% CI **[-0,2282; 0,1394]**; persalinan **-0,043** dengan 95% CI **[-0,2678; 0,2165]**; efek lemah; n=162/108; 27 wilayah; keduanya tidak terdeteksi.
- Uji ketahanan: CI lebar dan mencakup 0; tidak ada arah konsisten.
- Batasan: cakupan layanan bukan kualitas layanan; indikator >100% (estimasi) dan data administratif.
- Implikasi/aksi: jangan mengklaim layanan ibu hamil sebagai penjelas tunggal stunting; perlu analisis per wilayah/waktu.
- Chart terkait: C17 (rejected), C15 (deskriptif tetap)
- Referensi kode: `scripts/eda_robustness.py`.

### INS-010 — Cakupan tablet Fe1 lebih tinggi dari Fe3 dengan gap median 7,48 poin persen (2018)
- Status: validated
- Pertanyaan: Seberapa besar kesenjangan cakupan antar-jenis tablet Fe?
- Data/indikator: `mart.v_fe_coverage`, 2018, 27 wilayah.
- Metode: median cakupan FE1/FE3; gap per wilayah.
- Hasil: median **FE1 100,67%**, **FE3 94,91%**, gap **7,48 pp**; **0/27** wilayah FE3 > FE1.
- Uji ketahanan: pola searah di semua wilayah; bukan rata-rata yang didorong satu outlier.
- Batasan: penyebut estimasi ibu hamil; nilai >100% wajar secara administratif; data 2018 (FE1 berhenti setelahnya).
- Implikasi/aksi: fokus pada distribusi Fe3; chart hanya untuk 2013–2018.
- Chart terkait: C16 (approved, limited)
- Referensi kode: `scripts/eda_robustness.py`.

### INS-011 - Rasio puskesmas per 10.000 balita tidak menunjukkan daerah kekurangan kapasitas justru stunting tinggi
- Status: candidate (menunggu bootstrap per wilayah selesai)
- Pertanyaan: Apakah kapasitas puskesmas sebanding dengan beban?
- Data/indikator: `mart.v_capacity_ratios` puskesmas per 10.000 balita vs `stunting_pct`, 2019-2024; 160 pasangan.
- Metode: Spearman pooled/within-region/two-way; cluster bootstrap per wilayah 1.000 ulangan.
- Hasil: pooled **+0,221**; within-region +0,060; two-way **-0,094** dengan 95% CI **[-0,2848; 0,1348]** (efek lemah; n=160; 27 wilayah); asosiasi tidak terdeteksi. Cross-section 2019 rho **+0,499** (n=27), 2024 **+0,205** (n=27).
- Uji ketahanan: CI bootstrap mencakup 0; asosiasi positif cross-section tidak bertahan; kemungkinan confound ukuran/urbanisasi.
- Batasan: rasio fasilitas bukan kualitas/akses; denominators penimbangan.
- Implikasi/aksi: jangan membuat klaim "kapasitas rendah → stunting tinggi" dari rasio mentah; chart C19 ditolak.
- Chart terkait: C19 (rejected)
- Referensi kode: `scripts/eda_robustness.py`.

### INS-012 — Kebocoran cascade ANC kecil di median 2024, tetapi bervariasi hingga 5,2 poin persen
- Status: validated
- Pertanyaan: Di mana layanan ibu hamil "bocor"?
- Data/indikator: `anc_visit_pct` K1/K4/K6, 2024, n=27.
- Metode: median K1/K4/K6; gap per wilayah.
- Hasil: median **K1 94,74%**, **K4 93,68%**, **K6 88,37%**; gap median **K1−K4 0,74 pp**, **K4−K6 2,99 pp**. Gap K1−K4 terbesar: Kota Cirebon 5,22 pp, Pangandaran 4,81, Kota Banjar 3,84.
- Uji ketahanan: semua nilai 2024 (termasuk >100%) dipakai; pola gap kecil di median konsisten.
- Batasan: K4 tidak tersedia 2025; nilai >100% karena estimasi; 2022–2024 adalah jendela cascade lengkap.
- Implikasi/aksi: fokus pengawasan pada wilayah dengan gap terbesar, bukan mengklaim krisis cascade provinsi.
- Chart terkait: C15 (approved, limited 2022–2024)
- Referensi kode: `scripts/eda_robustness.py`; `scripts/availability_matrix.py`.

### INS-013 — Konvergensi beta lemah: daerah dengan stunting awal tinggi cenderung turun lebih banyak, tetapi tidak signifikan
- Status: candidate
- Pertanyaan: Apakah daerah tertinggal mengejar?
- Data/indikator: `stunting_pct` 2019 vs perubahan 2019→2024, n=27.
- Metode: Spearman level awal vs perubahan; slope OLS.
- Hasil: rho **−0,347** (p=0,076); slope **−0,803 pp/pp**.
- Uji ketahanan: arah negatif konsisten, tetapi p>0,05; sensitif terhadap dua perubahan ekstrem (Pangandaran/Indramayu).
- Batasan: dua titik waktu; regresi ke rata-rata; n=27.
- Implikasi/aksi: jangan klaim konvergensi; tampilkan sebagai eksplorasi jika ada.
- Chart terkait: C05 (candidate)
- Referensi kode: `notebooks/eda_phase3.md`.

### INS-014 — Sinyal ASI eksklusif negatif lemah dan belum cukup untuk klaim
- Status: candidate
- Pertanyaan: Apakah ASI eksklusif berkaitan dengan stunting?
- Data/indikator: `asi_eksklusif_pct` vs `stunting_pct`, 2019–2024; 188 pasangan.
- Metode: Spearman pooled/within-region/two-way; cluster bootstrap per wilayah belum dihitung.
- Hasil: pooled **-0,109**; within-region **-0,270**; two-way **-0,143**; efek lemah; p-value tidak ditampilkan sampai bootstrap per wilayah selesai.
- Uji ketahanan: arah negatif konsisten, tetapi pooled lemah; status candidate.
- Batasan: denominator ASI tidak tersedia; banyak nilai >100%; ekologis.
- Implikasi/aksi: kandidat untuk analisis lanjutan; belum layak chart final.
- Chart terkait: C11 (candidate)
- Referensi kode: `scripts/eda_robustness.py`.

### INS-015 — Kualitas data: 27 nol mencurigakan, 173 persentase >100% (semua 100–200%), 2 penyebut tidak masuk akal
- Status: validated
- Pertanyaan: Seberapa besar masalah kualitas yang membatasi analisis?
- Data/indikator: `core.observation.flags`, seluruh dataset.
- Metode: hitung baris per flag; audit penyebut; uji konsistensi.
- Hasil: `suspect_zero` 27; `over_100_target_estimate` 173; `over_100_invalid` 0; `bad_denominator` 2; `denominator_volatility` 7; `number_format_repaired` 4. Konsistensi stunting: 160 pasangan, MAE 1,15 pp, P90 3,05 pp, 23 deviasi >2 pp.
- Uji ketahanan: nilai tidak dipotong; flag dibawa ke view; analitik default dapat mengecualikan.
- Batasan: aturan flag adalah screening, bukan vonis; definisi beberapa indikator belum lengkap.
- Implikasi/aksi: halaman Metodologi & Kualitas Data wajib menampilkan angka ini; chart menampilkan penanda.
- Chart terkait: C06, C07
- Referensi kode: `scripts/audit_denominators.py`, `scripts/check_stunting_consistency.py`, `notebooks/eda_phase3.md`.

## Entri audit Fase 3b (2026-12-13)

Entri INS-016…INS-030 adalah hasil audit Fase 3b Tahap 1. Status `validated` berarti lolos uji ketahanan pada data 2026-12-12; **belum** berarti sudah dipromosikan ke `mart.insight` — modul analytics diperbarui di Tahap 2 setelah STOP & REVIEW. Rincian tabel per halaman ada di `docs/11-PHASE3B-AUDIT.md`.

### INS-016 — Cakupan persalinan fasyankes tercatat turun 11,03 poin persen (2021→2024), tetapi 2024 perlu verifikasi
- Status: validated
- Pertanyaan: Bagaimana cakupan persalinan di fasyankes?
- Data/indikator: `persalinan_fasyankes_pct`, 2021–2025, 27 wilayah.
- Metode: median per tahun; 2021→2024; median perubahan per wilayah; ulangi tanpa `over_100_target_estimate`.
- Hasil: median **99,50% → 88,47%** (−11,03 pp); **median perubahan per wilayah −8,14 pp, 18/27 turun**; 2023→2024 −7,64 pp, 16/27 turun; tanpa >100% **96,10% → 85,70%** (−10,40 pp; n=15→22); 27 nilai >100% tersebar 2021–2025; 2024 tertinggi Kota Bekasi 104,36%.
- Uji ketahanan: arah turun konsisten dengan/tanpa nilai >100%; penurunan 2024 tersebar di 16/27 wilayah.
- Batasan: satuan API salah (ORANG); nilai >100% target estimate; baseline 2021; 2024 bisa mencerminkan perubahan pelaporan.
- Implikasi/aksi: investigasi penurunan tercatat; jangan hanya membaca capaian target dan jangan klaim tren tanpa validasi 2024.
- Chart terkait: M3.

### INS-017 — ASI eksklusif naik 13,59 poin persen (2019→2024)
- Status: validated
- Pertanyaan: Bagaimana tren ASI eksklusif?
- Data/indikator: `asi_eksklusif_pct`, 2018–2025, 27 wilayah.
- Metode: median per tahun; ulangi tanpa 4 nilai >100%.
- Hasil: median **66,77% → 80,36% → 87,55%** (2019/2024/2025); +13,59 pp 2019→2024; tanpa >100% 66,60→80,36; 2018 n=26 (1 nol).
- Uji ketahanan: arah naik konsisten; 4 nilai >100% tidak mengubah arah.
- Batasan: denominator tidak tersedia; 2018 low base; 4 nilai >100%.
- Implikasi/aksi: tren positif; validasi denominator sebelum klaim capaian.
- Chart terkait: B1.

### INS-018 — IMD dan ASI eksklusif berasosiasi positif setelah kontrol wilayah dan tahun
- Status: validated
- Pertanyaan: Apakah IMD berkaitan dengan ASI eksklusif?
- Data/indikator: `imd_pct` vs `asi_eksklusif_pct`, 2019–2025; 189 pasangan.
- Metode: Spearman pooled/within-region/two-way; cluster bootstrap per wilayah 1.000 ulangan; ulangi tanpa >100%.
- Hasil: pooled **0,241**; within-region **0,252**; two-way **0,197** dengan 95% CI **[0,0049; 0,3556]** (efek lemah; n=189; 27 wilayah); tanpa >100% two-way **0,224** (n=185).
- Uji ketahanan: tiga pendekatan searah; CI bootstrap tidak mencakup 0, tetapi batas bawah mendekati 0; flag tidak membalik.
- Batasan: ekologis; kedua praktik dilaporkan; bukan sebab-akibat.
- Implikasi/aksi: wilayah IMD rendah cenderung ASI rendah; paket promosi menyusui digabung.
- Chart terkait: B2.

### INS-019 — Beban BBLR absolut terkonsentrasi di lima kabupaten
- Status: validated
- Pertanyaan: Berapa beban BBLR absolut dan di mana terkonsentrasi?
- Data/indikator: `mart.v_bblr_absolute` (BBLR% × bayi lahir), 2019–2023.
- Metode: median absolut per tahun; total dan top-5 2022; cek 2023 n=20.
- Hasil: median **707,4 (2019) → 664,3 (2022) → 564,1 (2023, n=20)**; total 2022 **20.078** bayi; top-5 **42,3%** (Sukabumi 1.925, Bogor 1.905, Garut 1.724, Bandung 1.637, Cianjur 1.297).
- Uji ketahanan: 2022 tahun terakhir n=26; 2023 tidak lengkap; pola top-5 stabil.
- Batasan: persen × bayi lahir; 2023 7 nol BBLR; denominator volatility.
- Implikasi/aksi: alokasi BBLR memakai jumlah, bukan hanya persen.
- Chart terkait: B4.

### INS-020 — Sanitasi layak naik 33,49 poin persen dan gap menyempit, tetapi 2025 adalah artefak ceiling
- Status: validated
- Pertanyaan: Bagaimana tren dan ketimpangan sanitasi layak?
- Data/indikator: `sanitasi_layak_pct`, 2014–2025, 27 wilayah.
- Metode: median, gap 100−x, perubahan absolut; CV mentah hanya diagnostik; cek nilai 2025.
- Hasil: median **62,29% → 95,78%** (2014→2024); **gap 100−x turun 37,71 → 4,22 pp**; kenaikan terbesar **2020→2021 +6,39 pp**, lalu melambat; CV mentah **0,344 → 0,167** hanya diagnostik; 2 nilai 2019 >100% (maks 173%); **2025 = 100,00% di 27/27 wilayah**.
- Uji ketahanan: tren 2014–2024 konsisten; gap absolut dan median searah; 2025 tidak dipakai karena ceiling.
- Batasan: definisi administratif; >100%; 2025 belum ber-flag.
- Implikasi/aksi: capaian membaik dan gap absolut menyempit; tandai 2025 tidak dapat dipakai sampai verifikasi.
- Chart terkait: S1, S9.

### INS-021 — Balita ditimbang turun 6,7% median per wilayah (2019→2023); 2024 turun tajam dan perlu verifikasi
- Status: validated
- Pertanyaan: Bagaimana tren cakupan penimbangan?
- Data/indikator: `balita_ditimbang_count`, 2019–2024, 27 wilayah.
- Metode: median per tahun; median perubahan per wilayah 2019→2023 dan 2019→2024; flag `bad_denominator` 2021; tanpa dua penyebut ekstrem.
- Hasil: **median tahunan 27 wilayah (bukan total)** **108.122 (2019) → 92.647 (2023) → 74.120 (2024)**; median perubahan per wilayah **−6,7% (2019→2023; 23/27 turun)** dan **−14,9% (2019→2024; 26/27 turun)**; total **3.175.075 → 2.636.149 (−17,0%)**; 2021/2022 n=25; dua penyebut 2021 (Kuningan 62, Cirebon 142) dikeluarkan.
- Uji ketahanan: arah turun konsisten setelah flag; rasio ditimbang/bayi lahir stabil 3,72→3,78 (2019→2023), sehingga penurunan 2019→2023 sejalan dengan penurunan kelahiran; 2024 turun tajam di luar pola itu. Total **3.175.075 → 2.636.149 (-17,0%)**, bukan total (angka 31,4% lama adalah selisih median-tahun). Kandidat anomali: Kab. Subang -40,7%, Purwakarta -36,2%, Bogor -34,8%, Indramayu -30,8%; Bogor menyumbang **28,5% dari penurunan total bersih** (26,2% dari jumlah penurunan semua wilayah yang turun). Satu wilayah naik: **Kab. Karawang +47.156 (+42,9%)**.
- Batasan: proxy, **jumlah tercatat, bukan angka partisipasi**; tanpa populasi balita; 2024 kemungkinan pelaporan belum lengkap.
- Implikasi/aksi: pantau penimbangan, tetapi validasi 2024 sebelum dipakai sebagai tren; jangan klaim partisipasi.
- Chart terkait: L4.

### INS-022 — Tenaga gizi per 10.000 balita naik hampir dua kali, puskesmas relatif stabil
- Status: validated
- Pertanyaan: Apakah kapasitas tenaga/fasilitas meningkat?
- Data/indikator: `mart.v_capacity_ratios`, 2019–2024.
- Metode: median per tahun; bandingkan 2019→2024; cek flag denominator.
- Hasil: nakes gizi **6,73 → 13,35** (+98%); puskesmas **3,70 → 4,51**; bidan per 1.000 ibu hamil **29,42 → 46,24**; posyandu aktif per 10.000 **111,5 → 211,1** (2019 n=25).
- Uji ketahanan: arah naik konsisten; 2021/2022 n=24/25.
- Batasan: rasio memakai denominator penimbangan; jumlah bukan kualitas.
- Implikasi/aksi: kapasitas tenaga gizi meningkat; bukan bukti kecukupan.
- Chart terkait: L1.

### INS-023 — Prioritas WASH 2024: empat wilayah, dua konsisten dengan 2023
- Status: validated
- Pertanyaan: Wilayah mana yang perlu prioritas WASH?
- Data/indikator: `sanitasi_layak_pct` × `stunting_pct`, 2024; robustness 2023.
- Metode: kuadran tertile sanitasi terendah × stunting tertinggi; ulangi 2023.
- Hasil: 2024 — Garut 91,34%/11,67%, Kab. Tasikmalaya 75,62%/9,20%, Kota Bandung 69,46%/8,85%, Kota Tasikmalaya 34,56%/17,08%; 2023 juga memuat Kab. Tasikmalaya dan Kota Tasikmalaya.
- Uji ketahanan: dua wilayah stabil; dua bergeser; median split menghasilkan 7 wilayah karena skewed — gunakan tertile.
- Batasan: deskriptif bersama, bukan kausal; sensitif ambang.
- Implikasi/aksi: 4 wilayah prioritas 2024, 2 konsisten; validasi lapangan.
- Chart terkait: S5.

### INS-024 — Komplikasi per 100 ibu hamil konstan 20% by construction
- Status: rejected
- Pertanyaan: Berapa komplikasi per 100 ibu hamil?
- Data/indikator: `komplikasi_ibu_hamil_est` / `ibu_hamil_count`, 2019–2023.
- Hasil: median per 100 = **20,0%** setiap tahun 2019–2023; 2023 range 19,993–20,008 (8 nilai unik); 2020–2022 memiliki outlier 26–30% akibat penyebut.
- Alasan rejected: dataset adalah perkiraan 20% dari ibu hamil; median hampir konstan dan tidak ada variasi substantif yang bisa dianalisis (QG2/QG5/QG10 gagal).
- Chart terkait: M5.

### INS-025 — Persalinan fasyankes–BBLR tidak robust terhadap penanganan flag
- Status: rejected
- Pertanyaan: Apakah persalinan fasyankes berkaitan dengan BBLR?
- Data/indikator: `persalinan_fasyankes_pct` vs `bblr_pct`, 2021–2025.
- Hasil: two-way rho **-0,138** (n=127); tanpa >100% n=100, rho **-0,397**; p-value tidak ditampilkan.
- Alasan rejected: arah/ukuran berubah drastis saat nilai >100% dikeluarkan; tidak robust (QG2).
- Chart terkait: M6.

### INS-026 — Praktik bayi tidak menunjukkan asosiasi robust dengan stunting
- Status: rejected
- Pertanyaan: Apakah ASI/IMD/BBLR berkaitan dengan stunting?
- Data/indikator: `asi_eksklusif_pct`, `imd_pct`, `bblr_pct` vs `stunting_pct`, 2019–2025.
- Hasil: ASI two-way **-0,143**; IMD **+0,040**; BBLR **+0,030**; n=188/162/154; p-value tidak ditampilkan.
- Alasan rejected: tidak ada asosiasi yang konsisten dan cukup kuat; BBLR cross-section hilang setelah kontrol (INS-007); ASI lemah (INS-014).
- Chart terkait: B5.

### INS-027 — Sanitasi–diare tidak menunjukkan asosiasi robust
- Status: rejected
- Pertanyaan: Apakah sanitasi berkaitan dengan diare?
- Data/indikator: `sanitasi_layak_pct` vs `diare_per_1000`, 2019–2024; n=184.
- Hasil: pooled **-0,092**; within **-0,179**; two-way **+0,013**; p-value tidak ditampilkan.
- Alasan rejected: arah tidak konsisten setelah kontrol tahun; tidak bisa menjadi dasar jalur sanitasi→diare.
- Chart terkait: S4, S7.

### INS-028 — Posyandu aktif % dan nakes gizi tidak berkaitan robust dengan stunting
- Status: rejected
- Pertanyaan: Apakah kapasitas posyandu/nakes gizi berkaitan dengan stunting?
- Data/indikator: `mart.v_posyandu_active_pct`, `nakes_gizi_per_10000_balita` vs `stunting_pct`, 2019–2024.
- Hasil: posyandu two-way **-0,122** (n=160); nakes gizi **-0,004** (n=157); p-value tidak ditampilkan.
- Alasan rejected: tidak robust; indikator % aktif juga invalid (lihat INS-029).
- Chart terkait: L6.

### INS-029 — Persentase posyandu aktif tidak reliabel
- Status: rejected
- Pertanyaan: Apakah % posyandu aktif dapat dipakai sebagai indikator?
- Data/indikator: `mart.v_posyandu_active_pct`, 2019–2025.
- Hasil: 2019 Kab. Cirebon **50.966,67%** (1.529 aktif/3 total); 2020 **16/27** wilayah = 100%; 2024 **14/27** = 100%; 2025 median **15,53%** (5 wilayah 0% flagged).
- Alasan rejected: denominator `posyandu_count` tidak konsisten/ceiling; bukan sinyal kinerja (QG7/QG2).
- Chart terkait: L2 (kualitas, bukan Inti).

### INS-030 — Data sanitasi 2025 tidak dapat dipakai (ceiling 100%)
- Status: validated (kualitas)
- Pertanyaan: Apakah data sanitasi 2025 dapat dipakai?
- Data/indikator: `sanitasi_layak_pct`, 2025.
- Hasil: **27/27 wilayah = 100,00%** (min=max=100); 2 nilai 2019 >100% (maks 173%); 1 nol 2018/2019.
- Uji ketahanan: bukan pola bertahap; semua wilayah tepat 100% menunjukkan ceiling/artefak pelaporan.
- Batasan: belum ada flag `ceiling_100`.
- Implikasi/aksi: tandai 2025 tidak dapat dipakai; verifikasi sumber; tambah flag.
- Chart terkait: S9.

## Ringkasan status
- **Validated: 18** (INS-001 s.d. INS-012 kecuali INS-007/008/009/011, ditambah INS-015; INS-016…INS-023 dan INS-030 dari audit 3b). INS-006 tetap validated karena CI bootstrap per wilayah tidak mencakup 0.
- **Candidate: 6** (INS-007, INS-008, INS-009, INS-011, INS-013, INS-014). Empat yang pertama adalah insight korelasi panel yang menunggu promosi setelah bootstrap; p-value tidak lagi ditampilkan.
- **Rejected: 6** (INS-024…INS-029; chart yang ditolak juga dicatat di `docs/06-CHART-CATALOG.md`).
- **Di `mart.insight` (API):** 9 `validated` + 4 `candidate` (INS-007/008/009/011) karena bootstrap per wilayah; entri log di luar modul analytics belum dipromosikan.
