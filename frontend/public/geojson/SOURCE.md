# GeoJSON — Batas Kabupaten/Kota Jawa Barat

File: `jabar-kabkota.geojson` (27 fitur, disederhanakan untuk web).

- **Sumber:** Badan Informasi Geospasial (BIG), layanan ArcGIS `BATASWILAYAH/BATAS_KABKOTA_AR`, layer 0.
- **URL query:** `https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH/BATAS_KABKOTA_AR/MapServer/0/query`
- **Filter:** `KDPKAB LIKE '32.%'`; geometri disederhanakan (`maxAllowableOffset=0.005`, presisi 4).
- **Diambil:** 2026-12-12. Skrip: `scripts/fetch_geojson.py`.
- **Atribusi:** "Batas wilayah: Badan Informasi Geospasial (BIG)".
- **Batasan:** dipakai untuk visualisasi, **bukan batas hukum/resmi**. BIG tidak menyertakan teks lisensi eksplisit pada layanan ini; penggunaan mengikuti ketentuan data terbuka pemerintah. Jangan mengekspor ulang sebagai batas resmi.
