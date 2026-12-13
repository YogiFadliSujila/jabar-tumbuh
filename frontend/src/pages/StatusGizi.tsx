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
import TrendBand from '../components/TrendBand'
import { ErrorState, LoadingState } from '../components/State'
import { useUrlFilters } from '../hooks/useUrlFilters'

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
    queryFn: () =>
      apiGet<ChangeRow[]>('/api/v1/analytics/yearly-change', { from: 2019, to: 2024 }),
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
  const changes = changeQuery.data?.data ?? []
  const burden = burdenQuery.data?.data ?? []
  const inequality = inequalityQuery.data?.data ?? []
  const regions = useMemo(
    () => new Map((regionsQuery.data?.data ?? []).map((region) => [region.code, region.name])),
    [regionsQuery.data],
  )
  const heatmap = useMemo(
    () =>
      (observationsQuery.data?.data ?? []).map((row) => ({
        region_code: row.region_code,
        region_name: regions.get(row.region_code) ?? String(row.region_code),
        year: row.year,
        value: row.flags.includes('suspect_zero') ? null : row.value,
        flags: row.flags,
      })),
    [observationsQuery.data, regions],
  )
  const relationPoints = useMemo(() => {
    const underweight = new Map(
      (underweightMapQuery.data?.data ?? [])
        .filter((row) => row.value !== null)
        .map((row) => [row.region_code, row.value as number]),
    )
    return (mapQuery.data?.data ?? [])
      .filter((row) => row.value !== null && underweight.has(row.region_code))
      .map((row) => ({
        region_code: row.region_code,
        region_name: row.region_name,
        x: underweight.get(row.region_code) as number,
        y: row.value as number,
      }))
  }, [mapQuery.data, underweightMapQuery.data])

  const loading =
    mapQuery.isLoading ||
    trendQuery.isLoading ||
    changeQuery.isLoading ||
    burdenQuery.isLoading ||
    inequalityQuery.isLoading ||
    underweightMapQuery.isLoading ||
    observationsQuery.isLoading ||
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
    regionsQuery.error ??
    giziQueries.find((query) => query.error)?.error

  if (loading) return <LoadingState />
  if (error) return <ErrorState message={error.message} />

  const base = trend.find((point) => point.year === 2019)
  const latest = trend.find((point) => point.year === 2024) ?? trend.at(-1)
  const latestInequality = inequality.find((row) => row.year === 2024) ?? inequality.at(-1)
  const topRate = [...burden].sort((a, b) => b.pct - a.pct)[0]
  const topBurden = [...burden].sort((a, b) => b.stunting_count - a.stunting_count)[0]

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Status Gizi</p>
        <h1 className="mt-1 text-2xl font-bold sm:text-3xl">Status gizi balita</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Stunting turun di median, tetapi ketimpangan antardaerah melebar. Angka 2024
          ditandai sebagai <strong>diduga undercount</strong> karena penimbangan turun 6,8%
          vs 2023; tahun 2023 adalah tahun lengkap terakhir untuk beban.
        </p>
      </header>

      <FilterBar />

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
        rows={mapQuery.data?.data ?? []}
        year={selectedYear}
        title={
          topRate
            ? `${topRate.region_name} tertinggi ${formatNumber(topRate.pct)}% pada ${selectedYear}`
            : `Sebaran stunting ${selectedYear}`
        }
        subtitle="Koroplet persentase; sel tak tersedia abu-abu. Batas BIG hanya visualisasi."
        note="Klik/arahkan untuk nilai; angka lengkap di tabel peringkat."
        flags={mapQuery.data?.meta.flags}
      />

      <TrendBand
        data={trend}
        title="Median stunting turun 4,02 pp (2019→2024), tetapi tidak seragam"
        subtitle="Median 27 kab/kota + pita IQR per tahun; 2014 n=25 karena 2 sel tidak tersedia."
        note="2020 melonjak +2,54 pp; 2024 diduga undercount karena penimbangan turun 6,8% vs 2023. Data administratif, bukan prevalensi survei."
        flags={trendQuery.data?.meta.flags}
      />

      <ChangeDumbbell
        data={changes}
        fromLabel="2019"
        toLabel="2024"
        title="Enam daerah memburuk saat 21 membaik (2019→2024)"
        subtitle="Perubahan poin persen per wilayah; 12 perubahan terbesar."
        note="Dua titik waktu; perubahan ekstrem perlu validasi lapangan."
      />

      <BubbleRateBurden
        data={burden}
        year={2024}
        title={
          topRate && topBurden
            ? `Tingkat tertinggi ${topRate.region_name}; beban terbesar ${topBurden.region_name}`
            : 'Tingkat vs beban stunting 2024'
        }
        subtitle="x=persen, y=jumlah kasus; ukuran=jumlah. 2024 diduga undercount; pembanding 2023: Garut 9,62%/17.805, Sukabumi 7,48%/14.671."
        note="Jumlah kasus bergantung cakupan penimbangan; bukan populasi balita."
      />

      <HeatmapRegionYear
        data={heatmap}
        title="Dua sel 2014 tidak tersedia; lonjakan 2020 terlihat di banyak wilayah"
        subtitle="Heatmap 27 wilayah × 2014–2024; sel abu-abu = tidak tersedia."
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

      <RelationScatter
        data={relationPoints}
        year={2024}
        xLabel="Underweight (BB/U)"
        yLabel="Stunting"
        title="Underweight dan stunting bergerak bersama pada 2024"
        subtitle="27 wilayah; panel 2019–2024 rho two-way 0,368 (CI 0,205–0,534), efek sedang; bukan hubungan independen."
        note="Keduanya memakai denominator penimbangan; data ekologis, bukan klaim sebab-akibat."
      />

      <NullFindingsBox insights={['INS-007', 'INS-008', 'INS-009', 'INS-011', 'INS-014']} />
      <p className="text-xs text-slate-500">
        G7 memakai kategori yang tidak saling eksklusif; G8 adalah asosiasi, bukan determinan
        independen. Sumber: Galura Jabar, data administratif.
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
