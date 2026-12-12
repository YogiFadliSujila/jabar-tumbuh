# Audit Penyebut (Denominator)

Dibuat: 2026-12-12T16:09:05.934767+00:00.
Aturan (ADR-010): `bad_denominator` = hilang/non-positif, <1% median wilayah, atau <1.000 untuk balita ditimbang; `denominator_volatility` = perubahan tahun-ke-tahun <0,25x atau >4x. Flag hanya menandai untuk review; nilai tidak dihapus.

## Ringkasan

| Dataset | Baris | Wilayah | bad_denominator | denominator_volatility |
|---|---:|---:|---:|---:|
| ibu_hamil_count | 270 | 27 | 0 | 0 |
| bayi_lahir_count | 135 | 27 | 0 | 3 |
| balita_ditimbang_count | 189 | 27 | 2 | 4 |

## Temuan

| Dataset | Wilayah | Tahun | Nilai | Median wilayah | Rasio | Flag | Nilai sebelumnya |
|---|---|---:|---:|---:|---:|---|---:|
| bayi_lahir_count | KABUPATEN TASIKMALAYA | 2022 | 6270.0 | 28788.0 | 0.2178 | denominator_volatility | 29183.0 |
| bayi_lahir_count | KABUPATEN TASIKMALAYA | 2023 | 26472.0 | 28788.0 | 0.9195 | denominator_volatility | 6270.0 |
| bayi_lahir_count | KABUPATEN INDRAMAYU | 2021 | 6769.0 | 24520.0 | 0.2761 | denominator_volatility | 28749.0 |
| balita_ditimbang_count | KABUPATEN KUNINGAN | 2021 | 62.0 | 62709.0 | 0.001 | bad_denominator, denominator_volatility | 48221.0 |
| balita_ditimbang_count | KABUPATEN KUNINGAN | 2022 | 69239.0 | 62709.0 | 1.1041 | denominator_volatility | 62.0 |
| balita_ditimbang_count | KABUPATEN CIREBON | 2021 | 142.0 | 144658.0 | 0.001 | bad_denominator, denominator_volatility | 122346.0 |
| balita_ditimbang_count | KABUPATEN CIREBON | 2022 | 151418.0 | 144658.0 | 1.0467 | denominator_volatility | 142.0 |

## Propagasi ke indikator turunan

### ibu_hamil_count

- cakupan tablet Fe (%)
- komplikasi per 100 ibu hamil
- rasio bidan per 1.000 ibu hamil
- Baris penyebut ber-flag membuat rasio turunan ikut ber-flag; indikator turunan tidak boleh masuk analitik default.

### bayi_lahir_count

- BBLR absolut (pct x bayi lahir)
- IMD absolut (bila dibuat)
- rasio layanan bayi per kelahiran
- Baris penyebut ber-flag membuat rasio turunan ikut ber-flag; indikator turunan tidak boleh masuk analitik default.

### balita_ditimbang_count

- stunting hitung-ulang (%)
- gizi buruk per 1.000 balita ditimbang
- underweight BB/U (%)
- diare per 1.000 balita ditimbang
- rasio puskesmas/posyandu/nakes per 10.000 balita
- Baris penyebut ber-flag membuat rasio turunan ikut ber-flag; indikator turunan tidak boleh masuk analitik default.
