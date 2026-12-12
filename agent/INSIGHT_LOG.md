# INSIGHT LOG — Daftar Temuan Bernilai
Satu entri per temuan. **Judul adalah kalimat temuan** (bukan "Grafik stunting per tahun"). Status: `candidate` → `validated` | `rejected`.
Temuan yang `validated` dimasukkan ke `mart.insight` oleh modul `analytics/`.

## Template
```
### INS-000 — <kalimat temuan, mengandung angka/arah>
- Status: candidate | validated | rejected
- Pertanyaan: …
- Data/indikator: <dataset_key, tahun, filter>
- Metode: <mis. Spearman rho, Gini per tahun, k-means k=4, selisih 2019→2024>
- Hasil: <angka kunci, n, CI/efek>
- Uji ketahanan: <hasil tanpa baris ber-flag; tanpa outlier; periode berbeda>
- Batasan: <data administratif? ekologis? n kecil? proxy denominator?>
- Implikasi/aksi: <keputusan apa yang terbantu>
- Chart terkait: <ID di 06-CHART-CATALOG.md>
- Referensi kode: <path skrip/query>
```

## Entri
(belum ada)
