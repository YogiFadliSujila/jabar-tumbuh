# PROGRESS — Log Kerja Agent
Entri terbaru di ATAS. Format laporan: lihat `AGENTS.md` §7. Jaga tetap ringkas; ringkas entri lama bila > 200 baris.

## Status saat ini
- Fase aktif: **3b Tahap 2c-1 + 2c-2b — PR #1 dan PR #2 terbuka, CI 2c-2b hijau, menunggu review preview**
- Tugas berikutnya: review preview; setelah disetujui merge PR #1 dengan rebase/merge commit, retarget PR #2 ke main, rebase, CI ulang
- Blocker: **jangan merge ke main sebelum preview disetujui**
- Terakhir diverifikasi: 2026-12-13 — lokal `make lint` bersih, `make test` **62 passed, 1 skipped**, `npm run build` sukses, Playwright **18 passed**; CI `49111996324` sukses; Vercel preview PR #2 Ready

## Catatan awal (dari penyusun template)
- Dua API sudah diperiksa manual: `stunting_pct` dan `anc_visit_pct`. Hasil ada di `docs/02-DATA-CATALOG.md` §Fakta terverifikasi. 20 dataset lain **belum** diperiksa.
- Parameter paginasi belum diketahui; respons menampilkan `per_page=100`.

## Log
### [T3b.2c-2b] banner survei, series_break, G8 konteks — 2026-12-13
Selesai: Banner **“Bukan prevalensi survei (SSGI/SKI)”** di Dashboard dan Status Gizi dengan pembanding **SSGI 2021 24,5%, SSGI 2022 20,2%, SKI 2023 21,7%** (Kemenkes); G2 punya toggle garis survei pada sumbu kanan (default mati). Flag diagnostik **`series_break`** (perubahan `stunting_pct` ≥50% saat denominator ±10%) dihitung saat baca, tersedia di `/api/v1/analytics/series-breaks`, dan ditampilkan di G1/G3/G4/G5. Produksi 2019–2024: **12 peristiwa di 9 wilayah; 20 wilayah-tahun ditandai** (termasuk satu tahun sesudah patahan). G3 memakai **18 wilayah tanpa patahan: 15 membaik, 3 memburuk, 9 dikecualikan**; G1/G4 memilih judul dari wilayah tanpa patahan. G8 diturunkan ke **Konteks**: regresi OLS + residual, 4 wilayah |z|≥1,5 (Garut +2,34; Kota Tasikmalaya +2,30; Kota Banjar −1,74; Kota Cimahi −1,55). Karawang (+47.156; +42,9%) dicatat di Metodologi. Teks `mart.insight` INS-001/004/005/006/015 diperbarui via `scripts/update_insight_series_break.py`. `get_engine` mendukung transaction pooler Supabase port 6543 (`prepare_threshold=None`).
File diubah: `backend/app/{core/config.py,db/{queries.py,database.py},ingestion/quality.py,api/analytics.py}`, `backend/tests/{test_api.py,test_quality.py}`, `scripts/{seed_ci_db.py,update_insight_series_break.py}`, `frontend/src/{App.tsx,pages/{StatusGizi,Overview,Methodology}.tsx,components/{SurveyScopeBanner,SeriesBreakBadge,TrendBand,ChangeDumbbell,BubbleRateBurden,IndicatorMapRank,HeatmapRegionYear,RelationScatter,InsightChart}.tsx,config/survey.ts,lib/seriesBreak.ts,api/client.ts,e2e/{foundation,dashboard}.spec.ts}`, `docs/{02,08,09,11}`, `agent/{DECISIONS.md,INSIGHT_LOG.md,PROGRESS.md}`.
Verifikasi: `make lint` bersih; `make test` (dengan `DATABASE_URL` port 6543) → **62 passed, 1 skipped**; `npm run build` sukses; `npm run lint` bersih; `npx playwright test` → **18 passed** (termasuk banner survei, ringkasan patahan, Karawang, 27 wilayah). `mart.insight` produksi: 5 baris ter-update. Screenshot lokal: banner tampil, G3 “3 memburuk, 15 membaik; 9 dikecualikan”, G4 “Kota Cirebon / Kab. Garut (6 wilayah ber-patahan)”.
Asumsi/keputusan: ambang `series_break` 50%/10% (config); flag tidak menghapus nilai; tahun patahan + 1 tahun sesudahnya ditandai; untuk periode 2019→2024 semua patahan dalam periode dihitung. Purwakarta 2022 **tidak** masuk flag karena denominator +16,3%; teks lama “relatif stabil” dikoreksi. L3 belum punya chart; flag dan penanda Bogor sudah didokumentasikan dan siap dipakai saat chart Layanan dibuat.
Risiko/catatan: preview Vercel masih di balik Vercel Authentication; backend Render belum memuat kode ini sampai PR #1 di-merge/deploy. Jangan merge sebelum preview disetujui. PR #1 tetap draft; PR #2 stacked. CI `49110981174` **sukses** (backend + frontend/Playwright) setelah seed sintetis diperbaiki agar tidak membuat patahan kedua di 2024; commit docs `ff6ad1d` sukses di CI `49111359880`; penanda L3 di placeholder `/layanan-pemantauan` (catatan Bogor pasca-patahan) sukses di CI `49111996324`.
Berikutnya: review preview; setelah disetujui merge PR #1 dengan rebase/merge commit, retarget PR #2 ke `main`, rebase, dan jalankan ulang CI.

### [T3b.2c-2] Status Gizi — 2026-12-13
Selesai: halaman `/status-gizi` menggantikan placeholder pada branch `phase3b-2c-2` (stacked di atas 2c-1). Delapan chart: G1 `IndicatorMapRank`, G2 `TrendBand`, G3 `ChangeDumbbell`, G4 `BubbleRateBurden`, G5 `HeatmapRegionYear`, G6 `InequalityChart`, G7 `MultiTrend` (3 kategori gizi buruk per 1.000), G8 `RelationScatter` 2024 + catatan panel rho 0,368/CI 0,205–0,534. KPI 2024/CV/2019→2024, filter URL, kotak null findings.
File diubah: `frontend/src/{App.tsx,pages/StatusGizi.tsx,components/{BubbleRateBurden,HeatmapRegionYear,InequalityChart,MultiTrend,RelationScatter}.tsx,e2e/foundation.spec.ts}`, `agent/PROGRESS.md`.
Verifikasi: `npm run build` sukses; `npm run lint` bersih; `npx playwright test` → **16 passed** (termasuk `/status-gizi` 8 chart, filter URL, rute lama). Data produksi lokal: map/trend/change/burden/inequality/underweight/gizi 200.
Asumsi/keputusan: G4 memakai 2024 dengan label undercount + pembanding 2023; G8 memakai cross-section 2024 n=27, panel dilaporkan di subjudul. G5 adalah chart Kualitas; G7 kategori tidak saling eksklusif.
Risiko/catatan: PR 2c-2 belum dibuat/di-merge; preview perlu disetujui. G7 pada CI synthetic kosong (data kategori tidak di-seed) tetapi production tersedia; e2e hanya memeriksa render.
PR: **#2** <https://github.com/YogiFadliSujila/jabar-tumbuh/pull/2> (draft; base `phase3b-2c-1`). Preview: <https://jabar-tumbuh-git-phase3b-2c-2-yogis-projects-b1fa4244.vercel.app> (perlu login Vercel). CI `49107854482` sukses (backend + frontend/Playwright). **Belum merge.**
Berikutnya: review preview PR #2 setelah PR #1 disetujui.

### [T3b.2c-1b] koreksi agregat, aturan median, CI frontend — 2026-12-13
Selesai: CORS hanya memakai scope terverifikasi `yogis-projects-b1fa4244`; rewrite `/api/v1/*` tetap sebelum catch-all. Audit agregat: total ditimbang **3.175.075→2.636.149 (-17,0%)**, median perubahan wilayah **-14,9%**; angka **31,4% lama** adalah selisih median-tahun, bukan total. Bogor menyumbang **28,5% penurunan total bersih** (26,2% dari jumlah penurunan semua wilayah yang turun); satu wilayah naik **Kab. Karawang +47.156 (+42,9%)**. Deret 2019–2023 Tasikmalaya/Indramayu ditambahkan. `denominator_volatility` diubah menjadi **<0,30x atau >4x median wilayah sendiri** (tahun menyimpang; bukan tahun pemulihan); backfill 3 baris (2022 Kuningan/Cirebon, 2023 Tasikmalaya). L3 default **27/27**, uji 3x **26/27**. Empat wilayah dianalisis patah vs bertahap: Bogor count 2023 patah saat ditimbang naik; Subang denominator 2023 patah; Purwakarta count 2022 patah; Indramayu bertahap. Stunting berbobot memakai **bobot tetap 2019** (6,93→4,97). CI ditambah job frontend: npm ci/lint/build + Playwright 16 tes.
File diubah: `backend/app/{core/config.py,db/queries.py,ingestion/{quality.py,normalize.py}}`, `backend/tests/{test_quality.py,test_normalize.py}`, `scripts/{audit_denominators.py,backfill_denominator_flags.py,seed_ci_db.py}`, `.github/workflows/ci.yml`, `.env.example`, `render.yaml`, `frontend/{vercel.json,src/api/client.ts}`, `docs/{02,08,09,10,11}`, `agent/{DECISIONS.md,INSIGHT_LOG.md,PROGRESS.md}`, `notebooks/denominator_audit.*`.
Verifikasi: `make lint` bersih; `make test` → **60 passed, 1 skipped**; backfill dry-run → 0 changes setelah apply; `npm run build` sukses; L3 default 27/27; CORS test actual preview scope 200/evil 400. **CI `49106779483` sukses**: job backend (lint, migrasi, seed, contract 59, ingestion 1) dan job frontend (npm ci, lint, build, Playwright 16). Preview `/api/v1/meta/derived` masih tertutup Vercel Authentication (curl mengembalikan halaman login), sehingga verifikasi JSON preview harus dilakukan setelah login; endpoint Render tujuan rewrite mengembalikan JSON.
Asumsi/keputusan: aturan median memakai 0,30x/4x; tahun pemulihan tidak lagi otomatis flag. Riwayat lama di PROGRESS tetap sebagai arsip; status saat ini memakai aturan baru.
Risiko/catatan: CI frontend job belum dieksekusi sampai commit/push; Vercel Preview auth menghalangi cek `curl`; `bayi_lahir_count` 2021/2022 masih dipakai sebagai denominator turunan hanya jika tidak ber-flag (2021 Indramayu/2022 Tasikmalaya dikecualikan).
Berikutnya: push + CI; review preview; 2c-2 Status Gizi.

### [T3b.2c-1a] PR guardrails, CI contract seed, uji kepekaan — 2026-12-13
Selesai: rute/nav tema di balik `VITE_ENABLE_THEME_ROUTES` (Preview true, Production false; fallback hostname preview); production build redirect rute baru ke halaman lama. CORS `CORS_ALLOW_ORIGIN_REGEX` default ber-scope tim Vercel aktual (`yogis-projects-b1fa4244`), bukan wildcard; Vercel Preview `VITE_API_BASE_URL`/flag didokumentasikan, plus rewrite same-origin `/api/v1/*` → Render sebagai fallback tanpa CORS. CI: Postgres 16 + migrasi + `scripts/seed_ci_db.py` (data sintetis) + `REQUIRE_DB_TESTS=1`; tes kontrak dan ingestion dipisah. Uji kepekaan: lonjakan `bayi_lahir_count` ≥2× = Kab. Tasikmalaya 2023 (4,22×) dan Kab. Indramayu 2022 (3,52×); **L3 2023 default aturan median = 27 wilayah**, uji 3× = 26 wilayah (Tasikmalaya keluar); prioritas Kab. Bogor 6.231/0,94 dan Kab. Bandung 13.321/1,01 per 1.000 bayi lahir. `CountYearControl`/config default G4-L3 = 2023, 2024 dengan peringatan.
File diubah: `.github/workflows/ci.yml`, `scripts/seed_ci_db.py`, `backend/app/{core/config.py,main.py}`, `backend/tests/{test_api.py,test_ingestion_db.py,test_catalog_parity.py}`, `frontend/src/{App.tsx,api/client.ts,components/Layout.tsx,components/CountYearControl.tsx,config/{features.ts,chartYears.ts}}`, `frontend/.env.example`, `.env.example`, `render.yaml`, `docs/{08,09,10,11}`, `agent/{PROGRESS.md}`.
Verifikasi: simulasi CI di DB baru `jabar_tumbuh_ci_test` → migrasi 0004, seed, **59 contract passed**, **1 ingestion passed**; `make lint` bersih; production build redirect `/status-gizi` → `/peta` dan nav lama; CORS preview scoped 200, `evil.vercel.app` 400; `npx playwright test` 16 passed (dev flag).
Asumsi/keputusan: seed sintetis hanya CI; bukan data Galura. Preview memakai API produksi lewat fallback/env; production flag harus tetap false sampai approval.
Risiko/catatan: PR belum dibuat dari mesin ini (butuh autentikasi GitHub); branch sudah di-push. Render/Vercel dashboard env tetap perlu diset bila fallback tidak dipakai.
PR: **#1** <https://github.com/YogiFadliSujila/jabar-tumbuh/pull/1> (draft). Preview: <https://jabar-tumbuh-git-phase3b-2c-1-yogis-projects-b1fa4244.vercel.app>. CI **sukses** terakhir `49104759808` (lint, migrasi, seed sintetis, contract tests, ingestion test). CORS regex memakai scope aktual `yogis-projects-b1fa4244`. **Belum merge**; menunggu approval preview.
Berikutnya: review preview; 2c-2 Status Gizi setelah disetujui.

### [T3b.2c-1] prasyarat 2c & fondasi UI — 2026-12-13
Selesai: (1) `test_ingestion_db.py` dijalankan terhadap DB dev → **1 passed**; CI diberi service `postgres:16`, migrasi 0004, dan `TEST_DATABASE_URL` agar tes integrasi jalan tiap PR (API tests tetap skip tanpa `DATABASE_URL` berisi data). (2) Rasio 2024 tidak dapat dihitung: `bayi_lahir_count` berakhir 2023 (0 baris 2024); dengan penyebut 2023 (bukan tahun sama) median 3,51 vs 3,82 (2023), ditimbang 2024 vs 2023 −6,8% (19/27 turun) → 2024 ditandai **diduga undercount** di G2/G4/KPI; G4 tetap 2024 dengan pembanding 2023. (3) L3 memakai 2023; dengan aturan lama 26/27, lalu aturan median 2026-12-13 menjadikannya **27/27 default** (Tasikmalaya 2022 dan Indramayu 2021 yang ber-flag; uji 3× = 26/27). (4) Deteksi ceiling otomatis: ≥90% baris 100 (min. 20 wilayah) → flag + warning sync, selain `ceiling_years`. (5) RLS `meta.derived_indicator` aktif; `anon`/`authenticated` tidak punya USAGE `meta`/`mart` atau SELECT view baru (uji SQL setara Security Advisor). (6) S1: kenaikan terbesar 2020→2021 +6,39 pp, lalu melambat; catatan data administratif. (7) Komponen `NullFindingsBox` + label efek INS-006 “sedang; CI lebar 0,33” (setelah aturan median, n=160). Fondasi UI: rute 5 tema + Dashboard/Metodologi, nav baru + tautan halaman lama, `useUrlFilters` (`?tahun=&wilayah=`), `FilterBar`, `TrendBand`, `ChangeDumbbell`, `IndicatorMapRank`, `ThemePlaceholder`.
File diubah: `.github/workflows/ci.yml`, `backend/app/{core/config.py,ingestion/normalize.py,analytics/insights.py}`, `backend/tests/{test_normalize.py,test_catalog_parity.py}`, `frontend/src/{App.tsx,api/client.ts,components/{Layout,FilterBar,TrendBand,ChangeDumbbell,IndicatorMapRank,NullFindingsBox}.tsx,hooks/useUrlFilters.ts,pages/ThemePlaceholder.tsx}`, `frontend/e2e/foundation.spec.ts`, `docs/{02,03,10,11}`, `agent/{INSIGHT_LOG.md,PROGRESS.md}`.
Verifikasi: `make lint` bersih; `make test` → **59 passed, 1 skipped**; `npm run build` sukses; `npx playwright test` → **16 passed** (termasuk 5 rute tema baru, filter URL, dan rute lama).
Asumsi/keputusan: 2c-1 hanya fondasi; halaman tema masih placeholder + kotak null findings; halaman lama dipertahankan di footer. `test_ingestion_db` sengaja tidak memakai DB produksi; DB dev `jabar_tumbuh_3b_test` dipakai lalu direstore.
Risiko/catatan: branch belum di-merge ke main; Vercel preview perlu disetujui. G4 2024 masih menampilkan angka yang diduga undercount; label/pembanding 2023 wajib tampil. CI service Postgres belum dieksekusi di GitHub hingga PR dibuat.
Berikutnya: buka PR `phase3b-2c-1` (<https://github.com/YogiFadliSujila/jabar-tumbuh/pull/new/phase3b-2c-1>) + review preview Vercel; setelah disetujui, 2c-2 Status Gizi. **Jangan merge ke main sebelum persetujuan.**

### [T3b.2b] migrasi 0004, registri turunan, bootstrap — 2026-12-13
Selesai: migrasi `0004_phase3b_catalog.sql` (longgarkan `grp`, 5 grup tema, backfill `ceiling_100` 27 baris sanitasi 2025, `meta.derived_indicator` 13 keys, `mart.v_sanitasi_gap_pct`, `mart.v_capacity_per_1000_births`). `normalize.py` menandai `ceiling_100` untuk `ceiling_years` di YAML; `config/datasets.yaml` memakai grup tema + `ceiling_years: [2025]`; generator membekukan 0002 dengan mapping legacy. Endpoint generik (`summary/trend/map`) melayani indikator turunan + `/meta/derived` + `category`; tests paritas YAML↔`meta.dataset`. Bootstrap per wilayah 1.000 ulangan untuk 5 insight korelasi; p-value dihapus; 4 insight menjadi `candidate`, INS-006 tetap `validated` (CI saat itu 0,2115-0,5321; setelah aturan median 2026-12-13: 0,2049-0,5343). ADR-012 diterima sementara; ADR-013 BPS diusulkan.
File diubah: `supabase/migrations/0004_phase3b_catalog.sql`, `config/datasets.yaml`, `scripts/generate_seed_sql.py`, `backend/app/{db/queries.py,api/indicators.py,api/meta.py,ingestion/manifest.py,ingestion/normalize.py,ingestion/quality.py,analytics/insights.py,core/config.py}`, `backend/tests/{test_api.py,test_normalize.py,test_catalog_parity.py}`, `docs/{02,03,04,10,11}`, `agent/{DECISIONS.md,INSIGHT_LOG.md,PROGRESS.md}`, `.gitignore`.
Verifikasi: backup `backups/pre_3b_20261213T105655Z.dump` (meta/core/mart); uji migrasi di DB dev `jabar_tumbuh_3b_test` (22 dataset/6.053 baris) lalu produksi; `make migrate` → 0004 applied; deploy commit `4213dd5`; produksi `/meta/derived` 13, `underweight_pct/summary?year=2024` n=27, `sanitasi_gap_pct` median 4,22, `sanitasi_layak_pct/trend` berakhir 2024 (2025 `ceiling_100` 27/27), insights 9 validated/4 candidate; `make lint` bersih; `make test` → **57 passed, 1 skipped**.
**Tes yang dilewati:** `backend/tests/test_ingestion_db.py` — `TEST_DATABASE_URL` tidak diset; ini tes integrasi sinkronisasi DB (bukan unit test). **curl_cffi:** hanya ada di `requirements-dev.txt` (0.17.1); tidak ada di `requirements.txt` produksi. **Render:** `SYNC_ENABLED=false`, tidak ada env `GALURA_*`; API hanya membaca DB/cache dan tidak memanggil Galura.
Asumsi/keputusan: `ceiling_100` hanya untuk tahun config; L3 default 2023 memakai `bayi_lahir_count` 27/27 setelah aturan median (uji 3× 26/27) dan label "bayi lahir ≠ populasi balita"; tren kapasitas sebagai jumlah absolut; rule Inti mengikuti data.
Risiko/catatan: **1 tes dilewati**: `test_ingestion_db.py` karena `TEST_DATABASE_URL` tidak diset (tes integrasi DB); frontend belum memakai field/indikator baru (2c); migrasi 0005 pengetatan `grp` belum dibuat; `curl_cffi` tidak ada di `requirements.txt` dan Render tidak memanggil Galura (diverifikasi).
Berikutnya: **2c UI**.

### [T3b.2a] hotfix endpoint flag-aware — 2026-12-13
Selesai: `trend`/`summary`/`map` dan endpoint analitik kini memakai flag inti; respons menambah `n_total`, `n_excluded`, `flags` per titik/baris, `usable`/`raw_value` untuk peta, serta `category_flags` cascade. INS-012 dihitung ulang dengan sensitivitas tanpa >100% (n=19; gap 1,72 pp).
File diubah: `backend/app/db/queries.py`, `backend/app/api/indicators.py`, `backend/app/api/analytics.py`, `backend/app/analytics/insights.py`, `backend/tests/test_api.py`, `docs/04-API-SPEC.md`, `agent/PROGRESS.md`.
Verifikasi: `make lint` bersih; `make test` → **54 passed, 1 skipped**; `python -m app.analytics.insights` → 13 insight; produksi Render **live** (commit `3497ef5`): stunting 2014 n=25/n_total=27/median 10,43; peta 2014 2 baris `value=null` (`suspect_zero`); BBLR 2023 n=20; cascade 2024 flags >100%; burden 27 baris.
Asumsi/keputusan: baris ber-flag inti dikeluarkan dari statistik; `over_100_target_estimate` tetap dipakai dengan label; `mart.insight` INS-012 menyimpan versi semua nilai + sensitivitas.
Risiko/catatan: frontend lama belum menampilkan flag baru; revisi §8 `docs/11` (rasio kapasitas, ceiling sanitasi, panel bootstrap, arah tren) belum diimplementasikan; skema 0004 belum diubah.
Berikutnya: **2b** — migrasi 0004 + registri turunan (branch baru, butuh persetujuan perubahan skema).

### [T3b.2a-revisi] uji arah tren & penyebut kapasitas — 2026-12-13
Selesai: menindaklanjuti 7 syarat review. Persalinan: median per wilayah −8,14 pp (2021→2024), 18/27 turun; 2023→2024 −7,64 pp, 16/27 turun; 2024 perlu verifikasi pelaporan. Balita ditimbang: median per wilayah −6,7% (2019→2023; 23/27 turun), sejalan dengan penurunan kelahiran (rasio ditimbang/bayi lahir 3,72→3,78); 2024 turun tajam di luar pola. Kapasitas: `balita_ditimbang_count` bukan populasi; `ibu_hamil_count`/`bayi_lahir_count` median 1,08 (P10 0,96; P90 1,18); ADR-012 diusulkan. Sanitasi 2025 ceiling 100% wajib di-flag dan dikeluarkan dari tren/KPI; indikator mendekati 100% memakai selisih 100−x.
File diubah: `docs/11-PHASE3B-AUDIT.md` (bagian revisi), `agent/DECISIONS.md` (ADR-012), `agent/INSIGHT_LOG.md` (INS-016/021), `agent/PROGRESS.md`.
Verifikasi: query DB read-only; angka dihitung ulang dari `core.observation`; `make test` masih 54 passed/1 skipped.
Asumsi/keputusan: L4 memakai 2019–2023 untuk tren utama; 2024 **diduga** belum lengkap (belum ada konfirmasi sumber, bukan label "provisional"); M3/L4 label "tercatat"; S5 label prioritas deskriptif; Dashboard final G1,G2,G4,M1,B1,S1 (+L3) dengan pengecualian Status Gizi maks. 3.
Risiko/catatan: ADR-012 belum diterima; data populasi balita eksternal belum ada; flag `ceiling_100` belum masuk migrasi.
Berikutnya: **2b** — migrasi 0004 (grup, `ceiling_100`, registri turunan) di branch baru.

### [T3b.1] audit & usulan IA 5 tema — 2026-12-13
Selesai: audit 8 instans chart lama + 4 tabel/kartu; matriks ketersediaan 22 indikator × 2005–2025 setelah flag; irisan tahun lintas-dataset; usulan rename `group` + pemindahan #22 ke `layanan_pemantauan`; uji 38 slot G/M/B/S/L (+S9 kualitas); usulan Dashboard 7 chart; 15 entri INSIGHT_LOG baru.
File diubah: `docs/11-PHASE3B-AUDIT.md` (baru), `agent/INSIGHT_LOG.md`, `agent/PROGRESS.md`. Tidak ada perubahan kode/config/UI.
Verifikasi: query DB read-only (`data_version=47`, 6.053 baris); angka kunci dicek ulang (median 7,60→3,58%; CV 0,525→0,744; ASI 66,77→80,36%; persalinan 99,50→88,47%; sanitasi 62,29→95,78%; **median tahunan** balita ditimbang 108.122→74.120); `docs/11` memuat tabel per halaman.
Asumsi/keputusan: 30 approved/9 rejected; 2025 sanitasi = ceiling 100% (belum ber-flag); komplikasi per 100 = 20% by construction; cakupan Fe hanya 2016–2018; `group` baru belum diterapkan.
Risiko/catatan: endpoint tren belum flag-aware; persentase posyandu aktif tidak reliabel; INS baru belum masuk `mart.insight` sampai Tahap 2.
Berikutnya: **STOP & REVIEW 3b** — persetujuan manusia sebelum perbaikan endpoint/registri dan UI.

### [RILIS] persetujuan produksi — 2026-12-13
Selesai: rilis produksi disetujui manusia. Web <https://jabar-tumbuh.vercel.app/>, API <https://jabar-tumbuh.onrender.com>; 22 dataset/6.053 baris/13 insight; smoke test + Playwright produksi lulus.
File diubah: `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: lihat entri T7.1–T7.5; working tree bersih.
Asumsi/keputusan: T7.4 (sync terjadwal) tetap opsional; CSV ditahan; CSP ditunda.
Risiko/catatan: free tier bisa tidur/jeda; jalankan `make sync` lokal/CI untuk memperbarui data; tinjau ulang ToS sebelum penggunaan komersial.
Berikutnya: operasional rutin (sync, pemantauan).

### [T7.1–T7.5] deploy produksi & smoke test — 2026-12-13
Selesai: API live di `https://jabar-tumbuh.onrender.com`, web di `https://jabar-tumbuh.vercel.app/`; CORS produksi diperbaiki ke origin Vercel; smoke test HTTP, e2e Playwright produksi, QA browser, dan README diperbarui.
File diubah: `README.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: smoke test lulus (22 dataset, 27 wilayah, 13 insight, cache HIT, preflight CORS 200, web 200); `PLAYWRIGHT_BASE_URL=https://jabar-tumbuh.vercel.app npm run test:e2e` → **9 passed**; `/docs` 200; header keamanan Vercel aktif; 0 panggilan Galura dari browser. Data 6.053 baris/`data_version=47`.
Asumsi/keputusan: DB Supabase dev dipakai sebagai DB produksi (satu proyek); sync dilakukan lokal (bukan Render); `SYNC_ENABLED=false`.
Risiko/catatan: free tier Render/Supabase bisa tidur/jeda; jadwal sync belum dibuat; CSP belum; pantau cold start.
Berikutnya: **STOP & REVIEW 4** — persetujuan rilis.

### [T7-prep] smoke test produksi — 2026-12-13
Selesai: `scripts/smoke_test.py` memeriksa `/health`, 22 dataset, 27 wilayah, 13 insight, data-quality, cache HIT, CORS preflight terhadap URL web, HTML frontend, dan tidak ada referensi Galura di HTML.
File diubah: `scripts/smoke_test.py`, `agent/PROGRESS.md`.
Verifikasi: lint bersih; belum dijalankan karena URL deploy belum ada.
Asumsi/keputusan: CORS diuji dengan `Origin` web produksi; jika Vercel preview berbeda, tambahkan ke `CORS_ALLOW_ORIGINS`.
Risiko/catatan: smoke test HTTP tidak menggantikan audit visual browser; jalankan juga Playwright/QA manual setelah live.
Berikutnya: manusia deploy Render/Vercel dan memberi URL; jalankan smoke test + STOP 4.

### [T6.1–T6.3] e2e, performa, aksesibilitas, keamanan — 2026-12-13
Selesai: Playwright 9 tes (8 halaman + peta + filter Explorer); lazy-load halaman; ECharts dipisah; benchmark API; Lighthouse; audit dependensi; security headers Vercel; robots.txt.
File diubah: `frontend/playwright.config.ts`, `frontend/e2e/dashboard.spec.ts`, `frontend/package.json`, `frontend/src/App.tsx`, `frontend/public/robots.txt`, `frontend/vercel.json`, `backend/app/core/config.py`, `backend/app/db/queries.py`, `docs/04-API-SPEC.md`, `docs/09-QUALITY-AND-TESTING.md`, `scripts/bench_api.py`, `notebooks/perf_api.md/json`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `npm run test:e2e` → **9 passed**; build awal **290 kB (gzip 92 kB)**, ECharts chunk 1,1 MB dimuat hanya halaman chart; Lighthouse **accessibility 1,0, best practices 1,0**, SEO 0,8 (robots.txt ditambahkan); `npm audit --omit=dev` 0; `pip check` bersih; cache hit <300 ms lokal.
Asumsi/keputusan: `data_version` di-cache 30 dtk agar cache hit tidak selalu query Supabase; CSP belum ditambahkan karena domain API produksi belum ada.
Risiko/catatan: ECharts chunk masih >500 kB; benchmark lokal bukan produksi; SEO perlu rerun setelah robots; deploy belum.
Berikutnya: T7.x — deploy (manusia membuat akun/URL).

### [T5.5–T5.8] peta, halaman sisa, QA — 2026-12-12
Selesai: batas kab/kota dari layanan resmi BIG (`BATAS_KABKOTA_AR`, 27 fitur, disederhanakan 0,005°), skrip fetch + catatan sumber; halaman Peta & Tren, Beban & Layanan, Determinan & Kapasitas; total 8 halaman; empty state Explorer.
File diubah: `scripts/fetch_geojson.py`, `frontend/public/geojson/jabar-kabkota.geojson`, `frontend/public/geojson/SOURCE.md`, `backend/tests/test_geojson.py`, `frontend/src/pages/MapTrend.tsx`, `Services.tsx`, `Determinants.tsx`, `App.tsx`, `Layout.tsx`, `Explorer.tsx`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `npm run build` + `npm run lint` lulus; peta 27 wilayah dirender; 8 halaman tanpa error konsol; GeoJSON 54.814 byte; tes kode wilayah 27/27.
Asumsi/keputusan: BIG tidak menyertakan lisensi eksplisit pada layanan; dipakai untuk visualisasi dengan atribusi, bukan batas hukum. Peta hanya 2024; belum ada tooltip tabel alternatif penuh untuk semua wilayah (tabel peringkat sudah ada).
Risiko/catatan: bundel JS 1,44 MB (gzip 471 kB) perlu code-splitting; audit aksesibilitas/keamanan dan e2e belum; STOP 3 menunggu review manusia.
Berikutnya: review UI/narasi; setelah disetujui, T6.1–T6.3.

### [T5.1–T5.8] frontend inti & QA visual — 2026-12-12
Selesai: scaffold Vite 9 + React 19 + TS; Tailwind v4; TanStack Query; React Router; ECharts; klien API bertipe; halaman Ringkasan, Ketimpangan, Beban & Layanan, Data Explorer, Kualitas Data, Metodologi; komponen `InsightChart` dengan sumber/catatan/flag/tabel; state loading/error; filter tahun Explorer di URL.
File diubah: `frontend/package.json`, `package-lock.json`, `vite.config.ts`, `tsconfig*.json`, `index.html`, `src/**`, `.env.example`, `README.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `npm run build` sukses (bundle 1,44 MB / gzip 469 kB — perlu code-splitting); `npm run lint` bersih; QA browser 5 halaman tanpa error konsol; Ringkasan menampilkan median 3,58%, perubahan −4,02 pp, CV 0,74; Kualitas menampilkan 160/162 pasangan, MAE 1,15 pp; CORS hanya origin `http://localhost:5173` (buka via localhost, bukan 127.0.0.1).
Asumsi/keputusan: template resmi Vite 9 memakai **oxlint**, bukan ESLint; tidak menambah dependensi linter kedua. `fetch` memakai `cache: no-store` agar data setelah sync tidak tertahan cache browser; cache server tetap aktif. API client memakai tipe lokal + `schema.ts` generated karena endpoint generik belum punya `response_model` spesifik.
Risiko/catatan: peta C02, halaman Determinan/Kapasitas, dan filter global penuh belum dibangun; GeoJSON perlu verifikasi lisensi (T5.5). Bundle besar; code-splitting di T6.2. STOP 3 belum dicapai.
Berikutnya: T5.5/T5.6 — peta & halaman sisa, lalu audit T5.7/T5.8.

### [T4.1–T4.7] API baca, cache, kontrak — 2026-12-12
Selesai: router meta, indikator, analitik (approved), insights, data-quality, admin guard; amplop `data`+`meta`; cache memori/Redis dengan kunci `data_version`; ETag/X-Cache; CORS allowlist; rate limit slowapi; error seragam; OpenAPI diekspor.
File diubah: `backend/app/api/*`, `backend/app/cache/__init__.py`, `backend/app/db/queries.py`, `backend/app/main.py`, `backend/app/schemas/api.py`, `backend/tests/test_api.py`, `backend/tests/test_cache.py`, `backend/tests/test_openapi.py`, `backend/openapi.json`, `Makefile`, `docs/04-API-SPEC.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make lint` bersih; `make test` → **52 passed, 1 skipped** (tes integrasi Postgres butuh env); manual semua endpoint approved → 200; panggilan kedua `X-Cache: HIT`; `admin/sync` → 403; OpenAPI memuat endpoint.
Asumsi/keputusan: endpoint hanya untuk chart approved; C05/C09/C13/C19 tidak dibuat. `admin/sync` sengaja tidak fetch (403/501) sesuai ADR-008. `summary` weighted hanya stunting_pct + tahun.
Risiko/catatan: tes kontrak bergantung DB dan skip di CI tanpa DB; rate limit belum punya tes otomatis; OpenAPI perlu diekspor ulang bila route berubah (`make openapi`).
Berikutnya: T5.1 — scaffold frontend.

### [T3.6] modul analytics & mart.insight — 2026-12-12
Selesai: `app.analytics.insights` menghitung 13 insight tervalidasi dari DB dan meng-upsert ke `mart.insight` (id, judul, statement, evidence JSON, metode, n, confidence, chart, data_version). CLI `python -m app.analytics.insights`.
File diubah: `backend/app/analytics/__init__.py`, `backend/app/analytics/insights.py`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make test` → 40 passed, 1 skipped; menjalankan modul → **13 insights** tersimpan, status `validated`, `data_version=47`; query `mart.insight` menampilkan INS-001…INS-015 (tanpa 013/014 candidate).
Asumsi/keputusan: hanya 13 insight validated yang disimpan; INS-013/014 tetap candidate. Angka dihitung ulang dari DB, bukan hardcode; judul memuat angka kunci.
Risiko/catatan: modul membutuhkan DB; belum ada tes integrasi khusus analytics (akan ditambah saat Fase 4/6). **Fase 3 selesai — STOP & REVIEW 2.**
Berikutnya: manusia menyetujui insight & chart final sebelum UI/API dibangun.

### [T3.4–T3.5] insight log & status chart — 2026-12-12
Selesai: `agent/INSIGHT_LOG.md` berisi **13 validated** + 2 candidate; `docs/06-CHART-CATALOG.md` memberi status approved/rejected + alasan untuk 22 chart.
File diubah: `agent/INSIGHT_LOG.md`, `docs/06-CHART-CATALOG.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: setiap angka dirujuk ke `notebooks/eda_phase3.md`/`eda_robustness.md`; temuan null (sanitasi/BBLR/layanan/kapasitas) tetap validated sebagai bukti tidak adanya asosiasi robust; chart approved: C01,C02,C03,C04,C06,C07,C08,C15,C16,C20,C22.
Asumsi/keputusan: C05/C09/C10/C11/C12/C13/C14/C17/C18/C19/C21 rejected untuk iterasi ini dengan alasan tertulis; C15/C16 dibatasi jendela data.
Risiko/catatan: keputusan chart harus disetujui manusia di STOP & REVIEW 2 sebelum UI. `mart.insight` belum diisi (T3.6).
Berikutnya: T3.6 — modul analytics yang menyimpan insight tervalidasi ke `mart.insight`.

### [T3.1–T3.3] EDA & uji ketahanan — 2026-12-12
Selesai: EDA dari DB (tren, ketimpangan, perubahan, beban, korelasi, layanan, kapasitas, guncangan) + uji ketahanan panel (pooled, within-region, two-way wilayah+tahun). Artefak: `notebooks/eda_phase3.md`, `notebooks/eda_robustness.md`, JSON masing-masing.
File diubah: `scripts/eda_phase3.py`, `scripts/eda_robustness.py`, `notebooks/eda_phase3.md`, `notebooks/eda_phase3.json`, `notebooks/eda_robustness.md`, `notebooks/eda_robustness.json`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: script berjalan dari DB 6.053 baris; `make lint` bersih; angka kunci: median 7,60→3,58%; CV 0,525→0,744; 2020 +2,54 pp; 21/27 membaik; BBLR two-way 0,030 (p=0,711); sanitasi two-way 0,068 (p=0,246); underweight two-way 0,369.
Asumsi/keputusan: korelasi panel mengeluarkan flag kualitas inti; korelasi bukan kausal; `number_format_repaired` dianggap nilai valid, bukan error.
Risiko/catatan: data administratif & ekologis; n=27; beberapa indikator >100% estimasi. Hasil null tetap dicatat.
Berikutnya: T3.4/T3.5 — insight log & status chart.

### [T2.1–T2.8] verifikasi database & gerbang Fase 2 — 2026-12-12
Selesai: Supabase terhubung; migrasi `0001`–`0003` diterapkan (ledger 3); seed 22 dataset + 27 wilayah; sync live pertama 22/22 sukses; **sync kedua 22/22 `skipped`**. Total **6.053 baris**, 0 duplikat kunci alami; setiap dataset cocok `raw.snapshot.total_rows` = `core.observation`. 11 view `mart.*` tereksekusi; tes integrasi Postgres lulus (success→skipped, count). `stunting_pct` dipulihkan ke 297 baris setelah tes.
File diubah: `agent/TASKS.md`, `agent/PROGRESS.md` (kode sudah di-commit sebelumnya).
Verifikasi: `make migrate` → 0001/0002/0003; `make sync` dua kali (run 1–22 sukses, run 23–44 skipped); `TEST_DATABASE_URL=... pytest tests/test_ingestion_db.py` → 1 passed; query view: stunting 162, gizi 486, underweight 189, diare 189, Fe 297, komplikasi 135, posyandu 189, BBLR 135, kapasitas 837, ketersediaan 189, flags 211.
Asumsi/keputusan: sync memakai koneksi pooler Supabase; `TEST_DATABASE_URL` memakai DB dev yang sama (hati-hati: tes menghapus/mengembalikan `stunting_pct`). `curl_cffi` hanya venv lokal.
Risiko/catatan: free tier Supabase bisa pause; RLS aktif tanpa policy publik; jangan jalankan tes integrasi di produksi. `mart.v_stunting_recompute` memuat 162 pasangan termasuk 2 penyebut buruk (flag), bukan 160.
Berikutnya: **T3.1** — EDA outcome/stunting.

### [T2.1-prep] runner migrasi & ledger — 2026-12-12
Selesai: tabel `meta.schema_migration` di `0001`; runner `scripts/apply_migrations.py` + `make migrate`; splitter SQL aman untuk string/komentar; urutan migrasi diuji. Runner membaca `DATABASE_URL`, tidak pernah mencetak DSN.
File diubah: `supabase/migrations/0001_init.sql`, `backend/app/db/migrations.py`, `scripts/apply_migrations.py`, `backend/tests/test_migrations.py`, `Makefile`, `README.md`, `docs/03-DATABASE-SCHEMA.md`, `docs/08-DEPLOYMENT.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make lint` bersih; `make test` → **40 passed, 1 skipped**; tanpa `.env`, runner `--dry-run` → exit 2 dengan pesan jelas; urutan file `0001`–`0003`.
Asumsi/keputusan: migrasi dicatat per file; 0001 boleh dijalankan ulang (idempotent) bila ledger belum ada. Runner memakai psycopg langsung, bukan SQLAlchemy, untuk eksekusi statement.
Risiko/catatan: belum ada koneksi DB; sintaks SQL/role Supabase belum teruji. `meta.schema_migration` memakai RLS tanpa policy; role `postgres` (owner) bypass.
Berikutnya: manusia membuat Supabase + mengisi `.env`; lalu `make migrate` dan verifikasi.

### [T2.9] dokumentasi skema — 2026-12-12
Selesai: `docs/03-DATABASE-SCHEMA.md` diselaraskan: daftar migrasi `0001`–`0003`, seed generated, view turunan, nama flag aktual, aturan unit/tipe dari manifest, alur ingestion, dan catatan koneksi.
File diubah: `docs/03-DATABASE-SCHEMA.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: review silang dengan `supabase/migrations/`, `normalize.py`, dan `load.py`; tidak ada klaim bahwa migrasi sudah diterapkan.
Asumsi/keputusan: dokumen menjelaskan niat + kenyataan kode; status penerapan DB tetap tercatat di PROGRESS.
Risiko/catatan: bila migrasi diubah saat verifikasi DB, perbarui dokumen pada commit yang sama.
Berikutnya: **T2.1** — manusia membuat Supabase, mengisi `DATABASE_URL`, lalu terapkan migrasi.

### [T2.8] view indikator turunan (SQL) — 2026-12-12
Selesai: migrasi `0003_derived_views.sql` berisi 10 view: stunting hitung-ulang, gizi buruk/underweight/diare per penyebut, cakupan Fe, komplikasi per 100, posyandu aktif, BBLR absolut, rasio kapasitas, ketersediaan indikator, dan baris ber-flag. Semua view membawa flags pembilang+penyebut.
File diubah: `supabase/migrations/0003_derived_views.sql`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: review SQL manual (join wilayah+tahun+kategori, pembagian nol dijaga `case when >0`, `create or replace`); **belum dieksekusi ke Postgres**. Tidak ada tes SQL otomatis karena DB belum ada.
Asumsi/keputusan: view memakai `category=''` untuk dataset tanpa kategori; rasio memakai penyebut `balita_ditimbang_count`/`ibu_hamil_count`/`bayi_lahir_count`; baris ber-flag tidak difilter.
Risiko/catatan: sintaks/tipe view harus diverifikasi di DB; jika ada error, perbaiki migrasi sebelum diterapkan ke produksi (belum ada DB produksi).
Berikutnya: T2.9 — dokumentasi skema.

### [T2.7] tes ingestion & integrasi Postgres — 2026-12-12
Selesai: tes normalisasi/flag/penolakan baris (sudah ada) + `test_ingestion_db.py` yang menguji sync dua kali (success lalu skipped) dan jumlah baris, otomatis skip bila `TEST_DATABASE_URL` tidak ada.
File diubah: `backend/tests/test_ingestion_db.py`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make test` → **37 passed, 1 skipped**; tes DB belum dijalankan (skip eksplisit), bukan klaim lulus.
Asumsi/keputusan: test DB harus sudah dimigrasi (`0001`–`0003`); data `stunting_pct` dihapus/dibersihkan hanya di DB test.
Risiko/catatan: idempotensi nyata (hash sama, upsert, stale cleanup) belum terbukti sampai DB tersedia; jalankan `TEST_DATABASE_URL=... make test`.
Berikutnya: T2.8 — verifikasi view turunan setelah migrasi.

### [T2.6] CLI ingestion live/offline — 2026-12-12
Selesai: `python -m app.ingestion.run` dengan `--all`/`--dataset`, `--from-raw`, `--dry-run`, `--force`; guard produksi (`APP_ENV=production` + `SYNC_ENABLED=false` → tolak), ringkasan flag per dataset, lanjut walau satu dataset gagal (exit 1).
File diubah: `backend/app/ingestion/run.py`, `backend/tests/test_run.py`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make test` → **37 passed**; `python -m app.ingestion.run --all --from-raw --dry-run` → 22 dataset/6.053 baris, flag sesuai profil, exit 0; unknown key → 2; production guard → 2.
Asumsi/keputusan: default live; pengembangan offline wajib `--from-raw`; `--dry-run` tidak menyentuh DB. `make sync` kini memanggil modul ini (tanpa flag; butuh `make setup-dev` + DB).
Risiko/catatan: integrasi DB belum diuji; `make sync` akan gagal sampai `DATABASE_URL` diisi dan migrasi diterapkan.
Berikutnya: T2.7 — tes integrasi idempoten (setelah DB).

### [T2.5] loader idempoten (kode) — 2026-12-12
Selesai: engine SQLAlchemy dari `DATABASE_URL`; loader mencatat `meta.sync_run`, menyimpan `raw.snapshot` hanya saat hash berubah (kecuali `--force`), upsert `core.observation`, menghapus baris stale via temp table, dan menandai run `success`/`skipped`/`failed`. Unit test memakai fake engine.
File diubah: `backend/app/db/database.py`, `backend/app/db/__init__.py`, `backend/app/ingestion/load.py`, `backend/app/core/config.py`, `backend/tests/test_load.py`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make test` → **33 passed** (sebelum CLI); skip hash sama, upsert saat hash berubah, partial load ditolak. **Belum dijalankan ke Postgres** — integrasi menunggu T2.1.
Asumsi/keputusan: transaksi terpisah untuk `sync_run` awal dan update akhir; snapshot hanya dianggap valid bila transaksi data sukses; `flags` dikirim sebagai string dipisah koma lalu `string_to_array`; payload JSONB.
Risiko/catatan: SQL Postgres (`jsonb`, `text[]`, temp table) belum teruji di server nyata; integration test wajib setelah `DATABASE_URL` tersedia.
Berikutnya: T2.6 — CLI `--all | --dataset`.

### [T2.4] normalisasi ketat & flag kualitas — 2026-12-12
Selesai: `normalize.py` memvalidasi wilayah/tahun/kategori, parsing desimal per `value_type`, menolak nilai tak terurai, memakai unit dari manifest, dan memasang flag `suspect_zero`, `negative`, `over_100_target_estimate`/`over_100_invalid`, `bad_denominator`/`denominator_volatility`, `number_format_repaired`; helper propagasi flag penyebut.
File diubah: `backend/app/ingestion/normalize.py`, `backend/tests/test_normalize.py`, `config/datasets.yaml`, `docs/02-DATA-CATALOG.md`, `agent/DECISIONS.md` (ADR-011), `supabase/migrations/0002_seed_catalog.sql` (regenerate), `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: seluruh **22 dataset / 6.053 baris** ternormalisasi tanpa error; flag: ANC 139 over-100-target, persalinan 27, ASI 4, sanitasi 2, IMD 1, nol 2+2+1+1+8+2+7+4, denominator 2 bad + 4 volatility + 3 bayi volatility, 4 count repaired; `make test` → **29 passed**.
Asumsi/keputusan: count float 3 digit = ribuan (ADR-011); semua nol diberi `suspect_zero`; baris rusak/duplikat/wilayah asing/tahun di luar manifest = gagal keras; `negative` flag (bukan hard fail).
Risiko/catatan: profil mentah underweight masih 14,962; turunan T2.8 wajib memakai observation ternormalisasi dan mempropagasikan flag penyebut.
Berikutnya: T2.5 — upsert idempoten + `meta.sync_run` (kode siap, eksekusi menunggu DB).

### [T2.3] fetch live/offline + hash snapshot — 2026-12-12
Selesai: loader manifest (`Dataset`, `Region`), `fetch_dataset` dengan dua mode (live via klien pluggable; offline dari `data/raw`), hash SHA-256 kanonik, metadata/halaman/total_data; tes offline + fake client.
File diubah: `backend/app/ingestion/manifest.py`, `backend/app/ingestion/fetch.py`, `backend/tests/test_fetch.py`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make test` → **21 passed**; loader 22 dataset/27 wilayah; fetch fixture 30 baris hash 64 char; hash tidak berubah saat urutan kunci JSON diacak, berubah saat nilai berubah.
Asumsi/keputusan: mode offline memakai `data/raw` (bukan fetch ulang) untuk dev/tes; mode live hanya lokal/CI. `fetched_at` pada mode offline adalah waktu baca, bukan waktu unduh asli.
Risiko/catatan: hash offline memakai baris; jika file raw ditulis ulang dengan urutan baris berbeda, hash berubah (kanonik per baris, bukan sortir baris). Snapshot `raw.snapshot` akan menyimpan hash ini.
Berikutnya: T2.4 — normalisasi & flag kualitas.

### [T2.2] migrasi seed katalog & wilayah — 2026-12-12
Selesai: `config/regions.yaml` (27 kab/kota, kode BPS) + generator SQL idempoten `0002_seed_catalog.sql` untuk `meta.dataset` (22) dan `core.region` (27); upsert aman diulang.
File diubah: `config/regions.yaml`, `scripts/generate_seed_sql.py`, `supabase/migrations/0002_seed_catalog.sql`, `backend/tests/test_seed_sql.py`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: generator `--check` → "Seed migration is up to date"; `make test` → **17 passed**; SQL tanpa karakter non-ASCII; 22 key dataset + 27 kode wilayah ada.
Asumsi/keputusan: seed di-generate dari YAML (bukan diedit tangan); nama wilayah dari snapshot `stunting_pct` 2026-12-12; `kode_provinsi=32`.
Risiko/catatan: migrasi belum diterapkan karena T2.1 (Supabase) belum ada. Jika kode/nama wilayah berubah di sumber, regenerate + review. `meta.dataset` unik pada seq/slug — jangan mengubah urutan tanpa migrasi.
Berikutnya: T2.3 — modul fetch (live/offline) + hash snapshot.

### [T1.14] tahan fitur CSV — 2026-12-12
Selesai: fitur unduh CSV dinyatakan **TAHAN** sampai ketentuan penggunaan Galura diperiksa manusia; catatan ditambahkan ke katalog data, panduan frontend, dan backlog (T5.9). Tidak ada endpoint/unduhan baru.
File diubah: `docs/02-DATA-CATALOG.md`, `docs/07-FRONTEND-GUIDE.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: pencarian `CSV|unduh|download` → tidak ada implementasi; hanya catatan penundaan dan syarat review.
Asumsi/keputusan: tabel Data Explorer tetap boleh dibangun; ekspor data mentah ditahan sampai izin/klarifikasi Diskominfo atau keputusan manusia setelah review ToS.
Risiko/catatan: fitur ini bisa diminta lagi di Fase 5; jangan diaktifkan tanpa persetujuan eksplisit.
Berikutnya: T2.x — siapkan migrasi/seed/ingestion yang tidak membutuhkan DB; T2.1 menunggu kredensial Supabase.

### [T1.13] matriks ketersediaan & status C15/C16 — 2026-12-12
Selesai: script matriks indikator × tahun (2005–2025) dengan penanda sel tidak lengkap; jendela chart dihitung. C15 K1/K4/K6 lengkap hanya **2022–2024**; C16 FE1/FE3 lengkap 27 wilayah hanya **2013–2018**. Status kandidat C15/C16 diperbarui + catatan ketersediaan.
File diubah: `scripts/availability_matrix.py`, `notebooks/availability_matrix.md`, `notebooks/availability_matrix.json`, `docs/02-DATA-CATALOG.md`, `docs/06-CHART-CATALOG.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: script → 22 dataset × 21 tahun; C15 2022,2023,2024; C16 2013–2018; `make lint` bersih.
Asumsi/keputusan: `*` = baris <27×kategori; kategori global per dataset, sehingga tahun dengan kategori belum lengkap ikut ditandai. C15/C16 tetap `candidate` tetapi dibatasi jendelanya; belum divalidasi.
Risiko/catatan: chart C15 perlu penanganan >100% dan flag; C16 tidak boleh memakai 2005–2012 tanpa catatan 25–26 wilayah.
Berikutnya: T1.14 — tahan CSV sampai review ToS.

### [T1.12] lengkapi laporan konsistensi stunting — 2026-12-12
Selesai: menambahkan P90 |selisih|, daftar lengkap 23 wilayah-tahun dengan |selisih| > 2 pp, dan ambang deviasi terdokumentasi ke laporan/JSON; bagian “selisih terbesar” diganti daftar menyimpang.
File diubah: `scripts/check_stunting_consistency.py`, `notebooks/consistency_stunting.md`, `notebooks/consistency_stunting.json`, `docs/02-DATA-CATALOG.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make lint` bersih; script → 162 pasangan, 160 dipakai, **P90 3,05 pp**, max 10,58 pp, **23 deviasi >2 pp**; angka median/MAE/Pearson tidak berubah.
Asumsi/keputusan: ambang deviasi 2 pp hanya untuk review, bukan batas statistik; daftar lengkap disimpan di JSON.
Risiko/catatan: 2020 mendominasi daftar deviasi (14 dari 23) — perlu catatan metodologi, bukan klaim sebab-akibat.
Berikutnya: T1.13 — matriks ketersediaan & status C15/C16.

### [T1.11] audit & aturan `bad_denominator` — 2026-12-12
Selesai: helper `classify_denominator`/`classify_denominator_change` + tes batas; audit tiga penyebut; tabel propagasi ke indikator turunan; artefak Markdown/JSON.
File diubah: `backend/app/ingestion/quality.py`, `backend/tests/test_quality.py`, `scripts/audit_denominators.py`, `notebooks/denominator_audit.md`, `notebooks/denominator_audit.json`, `docs/02-DATA-CATALOG.md`, `config/datasets.yaml`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make test` → **15 passed**; audit → `balita_ditimbang` 2 `bad_denominator` + 4 `denominator_volatility`; `ibu_hamil` 0/0; `bayi_lahir` 0 `bad_denominator` + 3 volatility (Tasikmalaya 2021-2023, Indramayu 2020-2021).
Asumsi/keputusan: <1% median wilayah + <1.000 khusus balita; YoY <0,25x/>4x; nilai tidak dihapus. Propagasi daftar turunan didokumentasikan; implementasi flag turunan di T2.4.
Risiko/catatan: flag volatility pada tahun pemulihan (2022/2023) ikut muncul — sengaja, untuk review; jangan otomatis membuang dua tahun tersebut.
Berikutnya: T1.12 — lengkapi laporan konsistensi stunting.

### [T1.10] taksonomi nilai >100% — 2026-12-12
Selesai: helper `classify_over_100` + tes batas; profil kini memisahkan `over_100_target_estimate` (100–200%) dan `over_100_invalid` (>200%), dengan bucket 100–110/110–125/125–150/150–200/>200 per dataset.
File diubah: `backend/app/ingestion/quality.py`, `backend/tests/test_quality.py`, `scripts/profile_datasets.py`, `notebooks/profile_datasets.md`, `notebooks/profile_datasets.json`, `docs/02-DATA-CATALOG.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make test` → **13 passed**; profil 22 dataset; semua 173 nilai >100% berada di 100–200 (target-estimate), **0 invalid**; bucket terbesar ANC 100–110 (107) dan 150–200 (2).
Asumsi/keputusan: ambang 200 dari `Settings.over_100_estimate_max_pct`; label target-estimate adalah screening, bukan klaim validitas. Nilai tidak dipotong.
Risiko/catatan: dataset tanpa dokumentasi penyebut estimasi (mis. IMD) tetap memakai label target-estimate; verifikasi metodologi sebelum analitik. UI wajib menampilkan catatan.
Berikutnya: T1.11 — audit & aturan `bad_denominator`.

### [T1.9] transport pluggable & curl_cffi dev-only — 2026-12-12
Selesai: klien Galura memakai transport yang dapat di-inject; `curl_cffi` menjadi dependensi dev (`requirements-dev.txt`), produksi hanya `httpx`; fallback `httpx` dengan peringatan; `SYNC_ENABLED=false` dan Render tidak lagi memuat URL/token Galura. Arsitektur/deployment diperbarui: fetch hanya lokal/CI (ADR-008).
File diubah: `backend/app/ingestion/galura.py`, `backend/tests/test_galura_client.py`, `backend/requirements.in`, `backend/requirements.txt`, `backend/requirements-dev.in`, `backend/requirements-dev.txt`, `backend/app/core/config.py`, `Makefile`, `README.md`, `.env.example`, `render.yaml`, `docs/01-ARCHITECTURE.md`, `docs/04-API-SPEC.md`, `docs/08-DEPLOYMENT.md`, `agent/DECISIONS.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make lint` bersih; `make test` → **12 passed**; simulasi `curl_cffi` tidak tersedia → `create_http_session()` mengembalikan `HttpxSession` (peringatan tercetak); `requirements.txt` tidak memuat `curl-cffi` (dev lock memuat 0.17.1).
Asumsi/keputusan: Render read-only; job sync lokal/CI memakai `make setup-dev`; admin sync produksi ditunda/nonaktif sampai T4.5.
Risiko/catatan: fallback `httpx` kemungkinan tetap 403 karena Cloudflare — hanya untuk import/tes, bukan pengganti `curl_cffi`. Runner sync membutuhkan akses jaringan + DB.
Berikutnya: T1.10 — taksonomi nilai >100%.

### [T1.8] fixture 22 dataset — 2026-12-12
Selesai: 22 fixture JSON (maks 30 baris/dataset) di `backend/tests/fixtures/`, mempertahankan kolom asli dan menyertakan contoh kualitas (nol, >100%, desimal koma, penyebut 2021 ekstrem); tes bentuk fixture ditambahkan.
File diubah: `scripts/make_fixtures.py`, `backend/tests/fixtures/*.json` (22 file), `backend/tests/test_fixtures.py`, `docs/02-DATA-CATALOG.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: script → 22/22 fixture, masing-masing 30 baris; `make lint` bersih; `make test` → **10 passed**; fixture `stunting_pct` memuat 2 nol, `anc_visit_pct` memuat desimal koma/>100%, `balita_ditimbang_count` memuat Kuningan 62 & Cirebon 142.
Asumsi/keputusan: fixture adalah subset representatif, bukan data penuh; `data/raw` tetap tidak di-commit.
Risiko/catatan: fixture mencerminkan snapshot 2026-12-12; jika sumber merevisi data, fixture perlu dibuat ulang. **Fase 1 selesai — menunggu STOP & REVIEW 1.**
Berikutnya: manusia memeriksa profil & daftar masalah kualitas; setelah disetujui, T2.1.

### [T1.7] lisensi & metadata 22 dataset — 2026-12-12
Selesai: skrip pengambil metadata `/api/datasets/{slug}` untuk 22 dataset; tabel produsen/klasifikasi/status/skor/tanggal diperbarui. Semua dataset `klasifikasi=public`, `validate=approve`, `data_score_status=sangat_baik`, produsen DINAS KESEHATAN, **tanpa field lisensi per-dataset**; Ketentuan Penggunaan portal (non-komersial, atribusi) berlaku.
File diubah: `scripts/fetch_dataset_metadata.py`, `notebooks/dataset_metadata.md`, `notebooks/dataset_metadata.json`, `docs/02-DATA-CATALOG.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: script → 22/22 metadata, tanpa error; semua `klasifikasi=public`; halaman Ketentuan Penggunaan dibaca 2026-12-12; `make lint` bersih.
Asumsi/keputusan: `klasifikasi=public` tidak otomatis berarti lisensi terbuka; syarat portal tetap berlaku. Tidak ada lisensi per-dataset yang bisa dicatat.
Risiko/catatan: pembatasan non-komersial & larangan pengambilan melawan hukum (ADR-007); tinjau ulang sebelum deploy publik/komersial. Metadata diperbarui sampai 2026-11-04; data tahun 2024/2025.
Berikutnya: T1.8 — simpan fixture kecil per dataset.

### [T1.6] uji konsistensi stunting — 2026-12-12
Selesai: skrip + laporan uji `stunting_count / balita_ditimbang_count x 100` vs `stunting_pct`; 162 pasangan 2019-2024, 2 penyebut ekstrem (Kuningan 62, Cirebon 142 pada 2021) dikeluarkan dan dicatat.
File diubah: `scripts/check_stunting_consistency.py`, `notebooks/consistency_stunting.md`, `notebooks/consistency_stunting.json`, `docs/02-DATA-CATALOG.md`, `config/datasets.yaml`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: script → 162 pasangan, 160 dipakai; median resmi 6,42% vs hitung-ulang 7,05%; selisih median -0,44 pp; MAE 1,15 pp; 137/160 dalam ±2 pp; Pearson 0,941; `make lint` bersih; `make test` 9 passed.
Asumsi/keputusan: ambang penyebut tidak masuk akal <1.000 (nilai lain minimal 6.615); angka resmi `stunting_pct` tetap dipakai untuk outcome; hitung-ulang hanya QA. Selisih 2020 (-1,94 pp median) dicatat tanpa klaim sebab-akibat.
Risiko/catatan: definisi penyebut resmi belum pasti (rasio implisit/aktual 1,094); dua baris 2021 harus ber-flag `suspect_zero`/`outlier` saat normalisasi Fase 2. `stunting_count` 2025 tidak dapat diuji karena `stunting_pct` berakhir 2024.
Berikutnya: T1.7 — catat lisensi/syarat penggunaan.

### [T1.5] katalog hasil profil & masalah kualitas — 2026-12-12
Selesai: `docs/02-DATA-CATALOG.md` §Hasil profil diisi tabel 22 dataset (baris, tahun, kategori, field nilai, nol, >100%, outlier, cakupan grid), daftar 7 masalah kualitas prioritas, implikasi flag, dan jawaban pertanyaan terbuka.
File diubah: `docs/02-DATA-CATALOG.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: seluruh angka tabel diturunkan dari `notebooks/profile_datasets.json`/`.md` (22 dataset, 6.053 baris); total nol/>100/outlier dicocokkan dengan ringkasan JSON; tidak ada angka baru di luar laporan.
Asumsi/keputusan: outlier IQR per tahun+kategori; nol pada dataset persen dan kapasitas diperlakukan `suspect_zero` sampai terbukti sebaliknya; >100% tidak dipotong.
Risiko/catatan: definisi rinci sebagian besar dataset belum diverifikasi (baru stunting); angka >100% memerlukan catatan penyebut estimasi di UI. Halaman Metodologi harus merujuk daftar ini.
Berikutnya: T1.6 — uji konsistensi `stunting_pct` vs `stunting_count / balita_ditimbang_count`.

### [T1.4] verifikasi schema 22 dataset — 2026-12-12
Selesai: seluruh 22 dataset diverifikasi terhadap respons asli; `config/datasets.yaml` kini memuat `value_field`, `category_field` (untuk 3 dataset), rentang `years`, dan `schema_verified: true` untuk semuanya; catatan tiap dataset diperbarui dengan temuan profil.
File diubah: `config/datasets.yaml`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: validasi otomatis terhadap `data/raw/*.json` + `notebooks/profile_datasets.json` → **errors: none**, 22/22 verified, tidak ada dataset hilang; `value_field`/`category_field` ada di kolom asli; rentang tahun cocok dengan profil.
Asumsi/keputusan: `years` ditulis sebagai `[tahun_awal, tahun_akhir]`; kategori hanya diisi bila API benar-benar memiliki kolom kategori. `persalinan_fasyankes_pct` tetap `value_type: percent` meski kolom `satuan` API salah (ORANG).
Risiko/catatan: nilai `satuan` API tidak selalu dapat dipercaya (mis. persalinan); unit UI harus mengikuti `config/datasets.yaml`, bukan kolom satuan mentah. Dataset dengan kategori tidak lengkap (ANC, tablet Fe) perlu penanganan khusus di analitik.
Berikutnya: T1.5 — tulis hasil profil ke `docs/02-DATA-CATALOG.md`.

### [T1.3] profil kualitas 22 dataset — 2026-12-12
Selesai: `scripts/profile_datasets.py` menghitung baris, kelengkapan wilayah/tahun/kategori, tipe & nilai non-numerik, nol, >100%, negatif, duplikat, outlier IQR, konsistensi `satuan`, dan hash; laporan Markdown + JSON.
File diubah: `scripts/profile_datasets.py`, `notebooks/profile_datasets.md`, `notebooks/profile_datasets.json`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: script → **22 dataset, 6.053 baris**; semua dataset 27/27 wilayah; **0 duplikat**; `make lint` bersih.
Temuan utama: (1) nilai >100% pada `anc_visit_pct` 139, `persalinan_fasyankes_pct` 27, `asi_eksklusif_pct` 4, `sanitasi_layak_pct` 2, `imd_pct` 1; (2) nol pada `stunting_pct` 2 (2014, resmi = data tidak tersedia), `bblr_pct` 8 (mayoritas 2023), `posyandu_aktif_count` 7, `nakes_gizi_count` 4; (3) kategori tidak lengkap: K6 ANC hanya 2022-2025 dan K4 tidak ada 2025; FE1 hanya 2005-2018, FE3 2005-2023, 2005-2012 hanya 25-26 wilayah; (4) `persalinan_fasyankes_pct` memakai `satuan=ORANG` meski nilai persen; (5) 80 nilai ANC dan 24 nilai sanitasi memakai desimal koma (sudah dinormalisasi di parser profil).
Asumsi/keputusan: outlier = di luar 1,5×IQR per grup tahun+kategori; outlier count besar (Bogor/Bandung) sebagian karena ukuran populasi, bukan otomatis error; cakupan grid memakai 27 wilayah × tahun × kategori.
Risiko/catatan: angka >100% harus ditampilkan dengan catatan penyebut estimasi; flag kualitas wajib masuk model data Fase 2.
Berikutnya: T1.4 — verifikasi schema & perbarui `config/datasets.yaml`.

### [T1.2] unduh 22 dataset penuh — 2026-12-12
Selesai: script `download_datasets.py` (fetch semua halaman, hash SHA-256, metadata, manifest ringkasan); `GaluraClient.fetch_dataset()` mengembalikan data + kolom + filter. Seluruh 22 dataset terunduh ke `data/raw/` (git-ignored).
File diubah: `scripts/download_datasets.py`, `backend/app/ingestion/galura.py`, `backend/tests/test_galura_client.py`, `Makefile`, `.github/workflows/ci.yml`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `python scripts/download_datasets.py --force` → **22 downloaded, 0 failed**, total **6.053 baris**; setiap dataset dicek `len(rows) == total_data`; `make lint` bersih; `make test` → **9 passed**; `git status` tidak memuat file `data/raw/*`.
Asumsi/keputusan: `per_page=100`, jeda 0,5 dtk; raw snapshot tidak di-commit, hanya manifest ringkasan yang ditulis di `data/raw/_manifest.json` (juga ignored). Rentang tahun berbeda per dataset (2005-2025).
Risiko/catatan: data dapat direvisi di sumber; hash tersimpan untuk deteksi perubahan. `tablet_fe_by_type` memiliki 869 baris (2005-2023) dan tidak penuh; `anc_visit_pct` 459 baris (2019-2025).
Berikutnya: T1.3 — profil kualitas data.

### [T1.1] klien Galura & penemuan paginasi — 2026-12-12
Selesai: klien API dengan timeout 30 dtk, throttle 0,5 dtk, retry 429/5xx (403 tidak di-retry), validasi amplop & jumlah baris; konfigurasi environment untuk parameter klien; 7 tes unit tanpa jaringan. Paginasi terverifikasi: `page` + `per_page` (bukan `limit`/`offset`).
File diubah: `backend/app/core/config.py`, `backend/app/core/__init__.py`, `backend/app/ingestion/galura.py`, `backend/app/ingestion/__init__.py`, `backend/tests/test_galura_client.py`, `backend/requirements.in`, `backend/requirements.txt`, `config/datasets.yaml`, `docs/02-DATA-CATALOG.md`, `agent/DECISIONS.md` (ADR-006/007), `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `make lint` → bersih; `make test` → **8 passed**; uji langsung `fetch_page` (`per_page=5` → `total_page=60`) dan `fetch_all` stunting → **297 baris** (id 1..297), cocok `total_data`. Probe paginasi: `page=2` mulai id 101, `per_page=300` → 1 halaman, `page=0`/`per_page=0` ditolak API.
Asumsi/keputusan: **STOP karena ToS** — Ketentuan Penggunaan Galura membatasi non-komersial & melarang skrip pengambilan secara melawan hukum; manusia mengonfirmasi proyek non-komersial, lanjut dengan atribusi + rate limit (ADR-007). Cloudflare memblokir `httpx` (403); transport memakai `curl_cffi` impersonate Chrome (ADR-006). Metadata resmi mengonfirmasi nilai 0 = data tidak tersedia.
Risiko/catatan: kepatuhan ToS bergantung pada penggunaan non-komersial; Cloudflare dapat berubah sewaktu-waktu; `curl_cffi` adalah dependensi baru (0.17.1). Batas atas `per_page` belum diketahui; default 100.
Berikutnya: T1.2 — unduh 22 dataset penuh ke `data/raw/<key>.json` + hash.

### [T0.5] CI lint & test — 2026-12-12
Selesai: workflow GitHub Actions untuk push ke `main`, pull request, dan dispatch manual; job backend Python 3.12 dengan cache pip, install `requirements.txt`, `ruff check`, `ruff format --check`, dan `pytest`.
File diubah: `.github/workflows/ci.yml` (baru), `.github/workflows/.gitkeep` (dihapus), `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: YAML di-parse dengan PyYAML (kunci `on` terbaca `True` sesuai YAML 1.1 — GitHub memakai YAML 1.2); perintah CI dijalankan lokal via `make lint` & `make test` → lulus (1 passed). Workflow belum dieksekusi di GitHub karena repo belum punya remote.
Asumsi/keputusan: versi action dikunci `actions/checkout@v7.0.1` dan `actions/setup-python@v7.1.0` (rilis terbaru dicek via GitHub API 2026-12-12); hanya job backend karena frontend di-scaffold Fase 5.
Risiko/catatan: bukti hijau di runner baru didapat setelah repo di-push; peringatan deprecation TestClient httpx2 tetap ada.
Berikutnya: gerbang Fase 0 — cek struktur, status git bersih, `.env` tidak ter-track. Lalu Fase 1 (T1.1).

### [T0.4] konfigurasi lint & test + Makefile lintas-platform — 2026-12-12
Selesai: konfigurasi ruff & pytest di `backend/pyproject.toml`; Makefile mendeteksi OS untuk executable venv; target `setup`, `api`, `web`, `test`, `lint`, `fmt`, `lock`, `sync`; target frontend otomatis dilewati sampai `frontend/package.json` ada.
File diubah: `Makefile`, `backend/pyproject.toml`, `README.md`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: GNU Make 4.4.1 (winget `ezwinports.make`); `make lint` → "All checks passed!" + "5 files already formatted" + skip frontend; `make test` → `1 passed` (peringatan deprecation TestClient httpx/httpx2 tetap muncul).
Asumsi/keputusan: pip-tools tidak dimasukkan ke requirements runtime; hanya dibutuhkan untuk `make lock` (sudah terpasang di venv lokal). Perintah frontend memakai `--if-present` dan guard wildcard.
Risiko/catatan: developer Windows perlu terminal baru agar PATH `make` aktif; `make sync` belum bisa dijalankan sampai Fase 2; peringatan Starlette `httpx2` dipantau saat upgrade.
Berikutnya: T0.5 — CI lint + test.

### [T0.3] endpoint health & tes kontrak — 2026-12-12
Selesai: aplikasi FastAPI minimal dengan `GET /health` (tanpa DB) dan skema respons `HealthResponse`; tes kontrak pertama.
File diubah: `backend/app/__init__.py`, `backend/app/main.py`, `backend/app/schemas/__init__.py`, `backend/app/schemas/health.py`, `backend/tests/test_health.py`, `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `python -m pytest tests/test_health.py -q` → `1 passed`; status 200, `content-type: application/json`, body `{"status":"ok"}`.
Asumsi/keputusan: `/health` di root (bukan `/api/v1`) sesuai `docs/04-API-SPEC.md`; versi app `0.1.0`.
Risiko/catatan: FastAPI 0.168/Starlette 1.10 memunculkan peringatan deprecation `httpx` → `httpx2` pada TestClient; belum diubah karena `httpx` masih dipakai klien ingestion. Peringatan loop scope pytest-asyncio akan dikonfigurasi di T0.4.
Berikutnya: T0.4 — konfigurasi ruff/pytest dan target `make`.

### [T0.2] venv backend & lock dependensi — 2026-12-12
Selesai: venv `backend/.venv` (Python 3.12.1) dibuat; dependensi dari `requirements.in` dipasang dan dikunci ke `backend/requirements.txt` via pip-tools 7.7.0.
File diubah: `backend/requirements.txt` (baru), `agent/TASKS.md`, `agent/PROGRESS.md`.
Verifikasi: `pip-compile` sukses; `pip install -r requirements.txt` sukses; `pip check` → "No broken requirements found"; import smoke test → fastapi 0.168.0, pydantic 2.14.4, sqlalchemy 2.1.10.
Asumsi/keputusan: versi diambil dari resolusi indeks saat instalasi (bukan ditebak) lalu dikunci; `.venv` tetap di-ignore.
Risiko/catatan: Makefile masih memakai aktivasi venv POSIX; di Windows target `make` belum bisa jalan (ditangani T0.4). Resolusi memilih pandas 3.x dan SQLAlchemy 2.1.x — perlu dijaga saat upgrade.
Berikutnya: T0.3 — `app/main.py` minimal + `/health` + tes.

### [T0.1] bootstrap repo & commit awal template — 2026-12-12
Selesai: repo Git pada branch `main` diinisialisasi; seluruh template di-commit; `.env` dan snapshot `data/raw/*` dipastikan ter-ignore.
File diubah: `agent/TASKS.md` (centang T0.1), `agent/PROGRESS.md` (status + laporan).
Verifikasi: `git check-ignore -v .env` → `.gitignore:2:.env`; `git check-ignore -v data/raw/contoh.json` → `.gitignore:17`; `git ls-files` kosong sebelum commit; `git status` bersih setelah commit.
Asumsi/keputusan: `.env` belum ada di working tree; `.env.example` hanya berisi placeholder, bukan rahasia.
Risiko/catatan: template belum punya kode backend/frontend; Makefile masih memakai sintaks aktivasi venv POSIX (dievaluasi di T0.2/T0.4).
Berikutnya: T0.2 — venv backend, pasang dependensi, bekukan `requirements.txt`.
