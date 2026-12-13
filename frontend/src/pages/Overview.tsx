import { useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import type { EChartsOption } from 'echarts'
import {
  apiGet,
  formatNumber,
  type ChangeRow,
  type Insight,
  type InequalityRow,
  type Observation,
  type TrendPoint,
} from '../api/client'
import InsightChart from '../components/InsightChart'
import SeriesBreakBadge from '../components/SeriesBreakBadge'
import SurveyScopeBanner from '../components/SurveyScopeBanner'
import { ErrorState, LoadingState } from '../components/State'
import { breakYearsInPeriod, detectSeriesBreaks } from '../lib/seriesBreak'

export default function Overview() {
  const trendQuery = useQuery({
    queryKey: ['trend', 'stunting_pct'],
    queryFn: () => apiGet<TrendPoint[]>('/api/v1/indicators/stunting_pct/trend'),
  })
  const changeQuery = useQuery({
    queryKey: ['yearly-change', 2019, 2024],
    queryFn: () =>
      apiGet<ChangeRow[]>('/api/v1/analytics/yearly-change', { from: 2019, to: 2024 }),
  })
  const inequalityQuery = useQuery({
    queryKey: ['inequality', 'stunting_pct'],
    queryFn: () =>
      apiGet<InequalityRow[]>('/api/v1/analytics/inequality', { indicator: 'stunting_pct' }),
  })
  const insightQuery = useQuery({
    queryKey: ['insights', 'validated'],
    queryFn: () => apiGet<Insight[]>('/api/v1/insights', { status: 'validated' }),
  })
  const observationsQuery = useQuery({
    queryKey: ['overview', 'stunting-observations'],
    queryFn: () =>
      apiGet<Observation[]>('/api/v1/observations', {
        indicator: 'stunting_pct',
        include_flagged: true,
        per_page: 500,
      }),
  })
  const denominatorQuery = useQuery({
    queryKey: ['overview', 'denominator-observations'],
    queryFn: () =>
      apiGet<Observation[]>('/api/v1/observations', {
        indicator: 'balita_ditimbang_count',
        include_flagged: true,
        per_page: 500,
      }),
  })

  const trend = useMemo(() => trendQuery.data?.data ?? [], [trendQuery.data])
  const changes = useMemo(() => changeQuery.data?.data ?? [], [changeQuery.data])
  const inequality = useMemo(() => inequalityQuery.data?.data ?? [], [inequalityQuery.data])
  const insights = useMemo(() => insightQuery.data?.data ?? [], [insightQuery.data])
  const seriesBreaks = useMemo(
    () =>
      detectSeriesBreaks(
        observationsQuery.data?.data ?? [],
        denominatorQuery.data?.data ?? [],
      ),
    [observationsQuery.data, denominatorQuery.data],
  )
  const changeRows = useMemo(
    () =>
      changes.map((row) => {
        const years = breakYearsInPeriod(seriesBreaks, row.region_code, 2019, 2024)
        return {
          ...row,
          flags: years.length ? ['series_break'] : [],
          series_break_year: years[0] ?? null,
          series_break_years: years,
        }
      }),
    [changes, seriesBreaks],
  )
  const latest = trend.at(-1)
  const base = trend.find((point) => point.year === 2019) ?? trend[0]
  const latestInequality = inequality.at(-1)
  const baseInequality = inequality.find((row) => row.year === 2019) ?? inequality[0]

  const trendOption = useMemo<EChartsOption>(
    () => ({
      tooltip: { trigger: 'axis' },
      legend: { bottom: 0 },
      grid: { left: 48, right: 16, top: 24, bottom: 48 },
      xAxis: { type: 'category', data: trend.map((point) => String(point.year)) },
      yAxis: { type: 'value', name: 'Persen', axisLabel: { formatter: '{value}%' } },
      series: [
        {
          name: 'Median',
          type: 'line',
          data: trend.map((point) => point.median),
          symbolSize: 7,
          lineStyle: { width: 3, color: '#0f766e' },
          itemStyle: { color: '#0f766e' },
        },
        {
          name: 'Q1',
          type: 'line',
          data: trend.map((point) => point.q1),
          symbol: 'none',
          lineStyle: { type: 'dashed', color: '#94a3b8' },
        },
        {
          name: 'Q3',
          type: 'line',
          data: trend.map((point) => point.q3),
          symbol: 'none',
          lineStyle: { type: 'dashed', color: '#94a3b8' },
        },
      ],
    }),
    [trend],
  )

  const sorted = useMemo(
    () => [...changeRows].sort((a, b) => a.change_pp - b.change_pp),
    [changeRows],
  )
  const display = useMemo(
    () => [...sorted.slice(0, 5), ...sorted.slice(-5)],
    [sorted],
  )
  const eligibleChanges = useMemo(
    () => changeRows.filter((row) => !row.series_break_years?.length),
    [changeRows],
  )
  const improved = eligibleChanges.filter((row) => row.change_pp < 0).length
  const worsened = eligibleChanges.filter((row) => row.change_pp > 0).length
  const excludedChanges = changeRows.length - eligibleChanges.length
  const changeOption = useMemo<EChartsOption>(
    () => ({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: 150, right: 24, top: 16, bottom: 32 },
      xAxis: { type: 'value', name: 'Poin persen' },
      yAxis: { type: 'category', data: display.map((row) => row.region_name) },
      series: [
        {
          type: 'bar',
          data: display.map((row) => ({
            value: row.change_pp,
            itemStyle: {
              color: row.change_pp <= 0 ? '#0f766e' : '#b91c1c',
              borderColor: row.series_break_years?.length ? '#b45309' : 'transparent',
              borderWidth: row.series_break_years?.length ? 2 : 0,
            },
          })),
        },
      ],
    }),
    [display],
  )

  if (
    trendQuery.isLoading ||
    changeQuery.isLoading ||
    inequalityQuery.isLoading ||
    observationsQuery.isLoading ||
    denominatorQuery.isLoading
  ) {
    return <LoadingState />
  }
  if (
    trendQuery.isError ||
    changeQuery.isError ||
    inequalityQuery.isError ||
    observationsQuery.isError ||
    denominatorQuery.isError
  ) {
    return (
      <ErrorState
        message={
          (
            trendQuery.error ??
            changeQuery.error ??
            inequalityQuery.error ??
            observationsQuery.error ??
            denominatorQuery.error
          )?.message ?? 'Kesalahan tidak diketahui'
        }
      />
    )
  }

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Ringkasan eksekutif</p>
        <h1 className="mt-1 text-2xl font-bold sm:text-3xl">
          Stunting layanan turun, tetapi ketimpangan antardaerah melebar
        </h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Median angka layanan 27 kabupaten/kota turun dari {formatNumber(base?.median)}% (
          {base?.year}) menjadi {formatNumber(latest?.median)}% ({latest?.year}), namun
          CV naik dari {formatNumber(baseInequality?.cv)} menjadi{' '}
          {formatNumber(latestInequality?.cv)}. Angka ini berasal dari pelaporan layanan
          Galura Jabar dan bukan prevalensi survei.
        </p>
      </header>

      <SurveyScopeBanner compact />

      <div className="grid gap-4 sm:grid-cols-3">
        <Kpi label="Median 2024" value={`${formatNumber(latest?.median)}%`} note="27 kab/kota" />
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

      <InsightChart
        title="Median stunting turun, tetapi rentang antardaerah melebar"
        subtitle="Garis median dengan Q1–Q3; 2014–2024. Baris nol mencurigakan dikeluarkan."
        note="Data administratif; lonjakan 2020 perlu dibaca bersama kualitas laporan."
        flags={trendQuery.data?.meta.flags}
        option={trendOption}
      >
        <table className="min-w-full text-left text-xs">
          <thead>
            <tr>
              <th className="p-2">Tahun</th>
              <th className="p-2">n</th>
              <th className="p-2">Median</th>
              <th className="p-2">Q1</th>
              <th className="p-2">Q3</th>
            </tr>
          </thead>
          <tbody>
            {trend.map((row) => (
              <tr key={row.year} className="border-t border-slate-100">
                <td className="p-2">{row.year}</td>
                <td className="p-2">{row.n}</td>
                <td className="p-2">{formatNumber(row.median)}%</td>
                <td className="p-2">{formatNumber(row.q1)}%</td>
                <td className="p-2">{formatNumber(row.q3)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </InsightChart>

      <InsightChart
        title={`${worsened} wilayah memburuk, ${improved} membaik${
          excludedChanges ? `; ${excludedChanges} dikecualikan karena patahan deret` : ''
        } (2019–2024)`}
        subtitle="Lima perbaikan terbesar dan lima perburukan terbesar, poin persen. Garis oranye = patahan deret."
        note="Wilayah ber-patahan tetap ditampilkan dan ditandai, tetapi tidak dihitung dalam judul. Perubahan dua titik waktu; validasi lapangan diperlukan untuk perubahan ekstrem."
        option={changeOption}
      >
        <table className="min-w-full text-left text-xs">
          <thead>
            <tr>
              <th className="p-2">Wilayah</th>
              <th className="p-2">2019</th>
              <th className="p-2">2024</th>
              <th className="p-2">Perubahan</th>
              <th className="p-2">Catatan</th>
            </tr>
          </thead>
          <tbody>
            {display.map((row) => (
              <tr key={row.region_code} className="border-t border-slate-100">
                <td className="p-2">{row.region_name}</td>
                <td className="p-2">{formatNumber(row.from_pct)}%</td>
                <td className="p-2">{formatNumber(row.to_pct)}%</td>
                <td className="p-2">{formatNumber(row.change_pp)} pp</td>
                <td className="p-2">
                  <SeriesBreakBadge years={row.series_break_years} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </InsightChart>

      <section>
        <h2 className="mb-3 text-lg font-semibold">Temuan tervalidasi</h2>
        <div className="grid gap-3 md:grid-cols-2">
          {insights.slice(0, 6).map((insight) => (
            <article key={insight.id} className="rounded-xl border border-slate-200 bg-white p-4">
              <p className="text-xs font-semibold text-teal-700">
                {insight.id} · {insight.chart_id ?? '—'} · {insight.confidence}
              </p>
              <h3 className="mt-1 font-semibold">{insight.title}</h3>
              <p className="mt-2 text-sm text-slate-600">{insight.statement}</p>
            </article>
          ))}
        </div>
      </section>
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
