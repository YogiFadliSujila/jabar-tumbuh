import { useMemo } from 'react'
import { useQueries, useQuery } from '@tanstack/react-query'
import {
  apiGet,
  formatNumber,
  type BurdenRow,
  type ChangeRow,
  type InequalityRow,
  type Observation,
  type TrendPoint,
} from '../api/client'
import BubbleRateBurden from '../components/BubbleRateBurden'
import ChangeDumbbell from '../components/ChangeDumbbell'
import FilterBar from '../components/FilterBar'
import HeatmapRegionYear from '../components/HeatmapRegionYear'
import IndicatorMapRank, { type MapRankRow } from '../components/IndicatorMapRank'
import InequalityChart from '../components/InequalityChart'
import MultiTrend from '../components/MultiTrend'
import NullFindingsBox from '../components/NullFindingsBox'
import RelationScatter from '../components/RelationScatter'
import SurveyScopeBanner from '../components/SurveyScopeBanner'
import TrendBand from '../components/TrendBand'
import { ErrorState, LoadingState } from '../components/State'
import { SURVEY_STUNTING } from '../config/survey'
import { useUrlFilters } from '../hooks/useUrlFilters'
import {
  breakYearFor,
  breakYearsInPeriod,
  detectSeriesBreaks,
} from '../lib/seriesBreak'

type Region = {
  code: number
  name: string
}

const GIZI_CATEGORIES = [
  'BALITA GIZI KURANG',
  'BALITA KURUS',
  'BALITA PENDEK',
]

export default function StatusGizi() {
  const { tahun } = useUrlFilters()
  const selectedYear = tahun ?? 2024

  const mapQuery = useQuery({
    queryKey: ['status-gizi', 'map', selectedYear],
    queryFn: () =>
      apiGet<MapRankRow[]>('/api/v1/indicators/stunting_pct/map', { year: selectedYear }),
  })
  const trendQuery = useQuery({
    queryKey: ['status-gizi', 'trend'],
    queryFn: () => apiGet<TrendPoint[]>('/api/v1/indicators/stunting_pct/trend'),
  })
  const changeQuery = useQuery({
    queryKey: ['status-gizi', 'change'],
    queryFn: () => apiGet<ChangeRow[]>('/api/v1/analytics/yearly-change', { from: 2019, to: 2024 }),
  })
  const burdenQuery = useQuery({
    queryKey: ['status-gizi', 'burden', 2024],
    queryFn: () => apiGet<BurdenRow[]>('/api/v1/analytics/burden-vs-rate', { year: 2024 }),
  })
  const inequalityQuery = useQuery({
    queryKey: ['status-gizi', 'inequality'],
    queryFn: () =>
      apiGet<InequalityRow[]>('/api/v1/analytics/inequality', { indicator: 'stunting_pct' }),
  })
  const underweightMapQuery = useQuery({
    queryKey: ['status-gizi', 'underweight-map', 2024],
    queryFn: () =>
      apiGet<MapRankRow[]>('/api/v1/indicators/underweight_pct/map', { year: 2024 }),
  })
  const observationsQuery = useQuery({
    queryKey: ['status-gizi', 'observations'],
    queryFn: () =>
      apiGet<Observation[]>('/api/v1/observations', {
        indicator: 'stunting_pct',
        include_flagged: true,
        per_page: 500,
      }),
  })
  const denominatorQuery = useQuery({
    queryKey: ['status-gizi', 'denominator-observations'],
    queryFn: () =>
      apiGet<Observation[]>('/api/v1/observations', {
        indicator: 'balita_ditimbang_count',
        include_flagged: true,
        per_page: 500,
      }),
  })
  const regionsQuery = useQuery({
    queryKey: ['meta', 'regions'],
    queryFn: () => apiGet<Region[]>('/api/v1/meta/regions'),
    staleTime: 60 * 60 * 1000,
  })
  const giziQueries = useQueries({
    queries: GIZI_CATEGORIES.map((category) => ({
      queryKey: ['status-gizi', 'gizi', category],
      queryFn: () =>
        apiGet<TrendPoint[]>('/api/v1/indicators/gizi_buruk_per_1000/trend', { category }),
    })),
  })

  const trend = trendQuery.data?.data ?? []
  const changes = useMemo(() => changeQuery.data?.data ?? [], [changeQuery.data])
  const burden = useMemo(() => burdenQuery.data?.data ?? [], [burdenQuery.data])
  const inequality = inequalityQuery.data?.data ?? []
  const observations = useMemo(
    () => observationsQuery.data?.data ?? [],
    [observationsQuery.data],
  )
  const denominators = useMemo(
    () => denominatorQuery.data?.data ?? [],
    [denominatorQuery.data],
  )
  const regions = useMemo(
    () => new Map((regionsQuery.data?.data ?? []).map((region) => [region.code, region.name])),
    [regionsQuery.data],
  )
  const seriesBreaks = useMemo(
    () => detectSeriesBreaks(observations, denominators),
    [observations, denominators],
  )

  const mapRows = useMemo<MapRankRow[]>(
    () =>
      (mapQuery.data?.data ?? []).map((row) => {
        const breakYear = breakYearFor(seriesBreaks, row.region_code, selectedYear)
        return {
          ...row,
          flags: breakYear ? [...row.flags, 'series_break'] : row.flags,
          series_break_year: breakYear ?? null,
        }
      }),
    [mapQuery.data, selectedYear, seriesBreaks],
  )
  const changeRows = useMemo<ChangeRow[]>(
    () =>
      changes.map((row) => {
        const years = breakYearsInPeriod(seriesBreaks, row.region_code, 2019, 2024)
        return {
          ...row,
          flags: years.length ? [...(row.flags ?? []), 'series_break'] : row.flags,
          series_break_year: years[0] ?? null,
          series_break_years: years,
        }
      }),
    [changes, seriesBreaks],
  )
  const burdenRows = useMemo<BurdenRow[]>(
    () =>
      burden.map((row) => {
        const breakYear = breakYearFor(seriesBreaks, row.region_code, 2024)
        return {
          ...row,
          flags: breakYear ? [...(row.flags ?? []), 'series_break'] : row.flags,
          series_break_year: breakYear ?? null,
        }
      }),
    [burden, seriesBreaks],
  )
  const heatmap = useMemo(
    () =>
      observations.map((row) => {
        const breakYear = breakYearFor(seriesBreaks, row.region_code, row.year)
        return {
          region_code: row.region_code,
          region_name: regions.get(row.region_code) ?? String(row.region_code),
          year: row.year,
          value: row.flags.includes('suspect_zero') ? null : row.value,
          flags: breakYear ? [...row.flags, 'series_break'] : row.flags,
        }
      }),
    [observations, regions, seriesBreaks],
  )
  const relationPoints = useMemo(() => {
    const underweight = new Map(
      (underweightMapQuery.data?.data ?? [])
        .filter((row) => row.value !== null)
        .map((row) => [row.region_code, row.value as number]),
    )
    return observations
      .filter(
        (row) =>
          row.year === 2024 &&
          row.value !== null &&
          row.value > 0 &&
          !row.flags.includes('suspect_zero') &&
          underweight.has(row.region_code),
      )
      .map((row) => ({
        region_code: row.region_code,
        region_name: regions.get(row.region_code) ?? String(row.region_code),
        x: underweight.get(row.region_code) as number,
        y: row.value as number,
      }))
  }, [observations, regions, underweightMapQuery.data])

  const loading =
    mapQuery.isLoading ||
    trendQuery.isLoading ||
    changeQuery.isLoading ||
    burdenQuery.isLoading ||
    inequalityQuery.isLoading ||
    underweightMapQuery.isLoading ||
    observationsQuery.isLoading ||
    denominatorQuery.isLoading ||
    regionsQuery.isLoading ||
    giziQueries.some((query) => query.isLoading)
  const error =
    mapQuery.error ??
    trendQuery.error ??
    changeQuery.error ??
    burdenQuery.error ??
    inequalityQuery.error ??
    underweightMapQuery.error ??
    observationsQuery.error ??
    denominatorQuery.error ??
    regionsQuery.error ??
    giziQueries.find((query) => query.error)?.error

  if (loading) return <LoadingState />
  if (error) return <ErrorState message={error.message} />

  const base = trend.find((point) => point.year === 2019)
  const latest = trend.find((point) => point.year === 2024) ?? trend.at(-1)
  const latestInequality = inequality.find((row) => row.year === 2024) ?? inequality.at(-1)

  const eligibleMap = mapRows.filter((row) => row.value !== null && !row.series_break_year)
  const topMapRate = [...eligibleMap].sort((a, b) => (b.value ?? 0) - (a.value ?? 0))[0]
  const flaggedMap = mapRows.filter((row) => row.series_break_year).length

  const eligibleChanges = changeRows.filter((row) => !row.series_break_years?.length)
  const improved = eligibleChanges.filter((row) => row.change_pp < 0).length
  const worsened = eligibleChanges.filter((row) => row.change_pp > 0).length
  const excludedChanges = changeRows.length - eligibleChanges.length

  const eligibleBurden = burdenRows.filter((row) => !row.series_break_year)
  const topRate = [...eligibleBurden].sort((a, b) => b.pct - a.pct)[0]
  const topBurden = [...eligibleBurden].sort((a, b) => b.stunting_count - a.stunting_count)[0]
  const excludedBurden = burdenRows.length - eligibleBurden.length

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Status Gizi</p>
        <h1 className="mt-1 text-2xl font-bold sm:text-3xl">Status gizi balita</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Angka layanan menunjukkan stunting turun di median, tetapi ketimpangan antardaerah
          melebar. Angka 2024 ditandai sebagai <strong>diduga undercount</strong> karena
          penimbangan turun 6,8% vs 2023; tahun 2023 adalah tahun lengkap terakhir untuk beban.
        </p>
      </header>

      <SurveyScopeBanner />

      <FilterBar />

      {seriesBreaks.length > 0 && (
        <p className="rounded-lg border border-amber-200 bg-white px-3 py-2 text-xs text-amber-900">
          <strong>{seriesBreaks.length} peristiwa patahan deret</strong> terdeteksi pada{' '}
          {new Set(seriesBreaks.map((event) => event.region_code)).size} wilayah: perubahan
          angka ≥50% saat penyebut penimbangan bergerak ≤10%. Wilayah ber-patahan ditandai dan
          tidak dipakai untuk judul “terbaik/terburuk”; nilainya tetap ditampilkan.
        </p>
      )}

      <div className="grid gap-4 sm:grid-cols-3">
        <Kpi label="Median 2024" value={`${formatNumber(latest?.median)}%`} note="n=27; diduga undercount" />
        <Kpi
          label="Perubahan 2019→2024"
          value={`${formatNumber((latest?.median ?? 0) - (base?.median ?? 0), 2)} pp`}
          note="Median; negatif = membaik"
        />
        <Kpi
          label="CV 2024"
          value={formatNumber(latestInequality?.cv)}
          note="Naik = ketimpangan relatif melebar"
        />
      </div>

      <IndicatorMapRank
        rows={mapRows}
        year={selectedYear}
        title={
          topMapRate
            ? `${topMapRate.region_name} tertinggi ${formatNumber(topMapRate.value)}% pada ${selectedYear}`
            : `Sebaran stunting ${selectedYear}`
        }
        subtitle="Koroplet persentase; garis oranye = patahan deret; sel tak tersedia abu-abu. Batas BIG hanya visualisasi."
        note={
          flaggedMap > 0
            ? `${flaggedMap} wilayah ber-patahan pada tahun ini tetap ditampilkan, tetapi tidak dipakai untuk judul tertinggi.`
            : 'Klik/arahkan untuk nilai; angka lengkap di tabel peringkat.'
        }
        flags={mapQuery.data?.meta.flags}
      />

      <TrendBand
        data={trend}
        title="Median stunting turun 4,02 pp (2019→2024), tetapi tidak seragam"
        subtitle="Median 27 kab/kota + pita IQR per tahun; 2014 n=25 karena 2 sel tidak tersedia."
        note="2020 melonjak +2,54 pp; 2024 diduga undercount karena penimbangan turun 6,8% vs 2023. Data administratif, bukan prevalensi survei; garis survei opsional memakai sumbu kanan dan skala berbeda."
        flags={trendQuery.data?.meta.flags}
        survey={SURVEY_STUNTING}
        surveyNote="Pembanding survei: SSGI 2021 24,5%; SSGI 2022 20,2%; SKI 2023 21,7%. Metode dan cakupan berbeda; jangan membaca selisih langsung sebagai perubahan prevalensi."
      />

      <ChangeDumbbell
        data={changeRows}
        fromLabel="2019"
        toLabel="2024"
        title={`${worsened} wilayah memburuk, ${improved} membaik${
          excludedChanges ? `; ${excludedChanges} dikecualikan karena patahan deret` : ''
        } (2019→2024)`}
        subtitle="Perubahan poin persen per wilayah; 12 perubahan terbesar. Garis putus-putus = patahan deret dalam periode."
        note="Wilayah ber-patahan tetap ditampilkan dan ditandai, tetapi tidak dihitung dalam judul. Dua titik waktu; perubahan ekstrem perlu validasi lapangan."
      />

      <BubbleRateBurden
        data={burdenRows}
        year={2024}
        title={
          topRate && topBurden
            ? `Tingkat tertinggi ${topRate.region_name}; beban terbesar ${topBurden.region_name}${
                excludedBurden ? ` (${excludedBurden} wilayah ber-patahan ditandai)` : ''
              }`
            : 'Tingkat vs beban stunting 2024'
        }
        subtitle="x=persen, y=jumlah kasus; ukuran=jumlah. 2024 diduga undercount; pembanding 2023: Garut 9,62%/17.805, Sukabumi 7,48%/14.671. Titik bergaris oranye = patahan deret."
        note="Jumlah kasus bergantung cakupan penimbangan; bukan populasi balita. Judul memakai wilayah tanpa patahan; wilayah ber-patahan tetap di chart dan tabel."
      />

      <HeatmapRegionYear
        data={heatmap}
        title="Dua sel 2014 tidak tersedia; patahan deret ditandai"
        subtitle="Heatmap 27 wilayah × 2014–2024; ⚠ = patahan deret; sel abu-abu = tidak tersedia."
        note="Flag adalah screening; nilai 0 tidak ditampilkan sebagai 0%."
      />

      <InequalityChart
        data={inequality}
        title="Ketimpangan relatif naik saat median turun (2019→2024)"
        subtitle="CV, Gini, dan P90/P10 per tahun; n=27."
        note="Gini pada n kecil bias; gunakan bersama CV dan rasio persentil."
      />

      <MultiTrend
        series={giziQueries.map((query, index) => ({
          name: GIZI_CATEGORIES[index],
          data: query.data?.data ?? [],
        }))}
        title="Gizi kurang, kurus, dan pendek bergerak berbeda per 1.000 balita ditimbang"
        subtitle="Median per kategori 2019–2024; kategori tidak saling eksklusif."
        note="Jangan menjumlahkan kategori; denominator penimbangan dan flag 2021/2022 perlu dibaca."
        unit="/1.000"
      />

      <section className="space-y-3 border-t border-slate-200 pt-6">
        <div>
          <p className="text-sm font-semibold text-teal-700">Konteks, bukan determinan</p>
          <h2 className="text-xl font-semibold">Wilayah yang menyimpang dari pola underweight–stunting</h2>
          <p className="mt-1 max-w-3xl text-sm text-slate-600">
            BB/U dan TB/U diukur pada anak yang sama, sehingga korelasi sedang wajar. Grafik ini
            mencari wilayah yang <strong>menyimpang dari pola</strong>, bukan menguji determinan
            atau sebab-akibat. Penyimpangan dapat mencerminkan perbedaan cakupan penimbangan atau
            pengukuran.
          </p>
        </div>
        <RelationScatter
          data={relationPoints}
          year={2024}
          xLabel="Underweight (BB/U)"
          yLabel="Stunting"
          title="Konteks: wilayah yang menyimpang dari pola underweight–stunting (2024)"
          subtitle="27 wilayah; garis putus-putus = regresi OLS; titik oranye = |z residual| ≥ 1,5."
          note="Bukan klaim sebab-akibat. Panel 2019–2024 rho two-way 0,368 (CI 0,205–0,534), efek sedang; angka ini hanya konteks."
        />
      </section>

      <NullFindingsBox insights={['INS-007', 'INS-008', 'INS-009', 'INS-011', 'INS-014']} />
      <p className="text-xs text-slate-500">
        G7 memakai kategori yang tidak saling eksklusif; G8 adalah konteks, bukan determinan.
        Sumber: Galura Jabar, data administratif.
      </p>
    </div>
  )
}

function Kpi({ label, value, note }: { label: string; value: string; note: string }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4">
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
      <p className="mt-1 text-2xl font-bold text-teal-800">{value}</p>
      <p className="mt-1 text-xs text-slate-500">{note}</p>
    </div>
  )
}
