import { useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import type { EChartsOption } from 'echarts'
import { apiGet, formatNumber, type InequalityRow } from '../api/client'
import InsightChart from '../components/InsightChart'
import { ErrorState, LoadingState } from '../components/State'

export default function Inequality() {
  const query = useQuery({
    queryKey: ['inequality', 'stunting_pct'],
    queryFn: () =>
      apiGet<InequalityRow[]>('/api/v1/analytics/inequality', { indicator: 'stunting_pct' }),
  })
  const rows = useMemo(() => query.data?.data ?? [], [query.data])
  const option = useMemo<EChartsOption>(
    () => ({
      tooltip: { trigger: 'axis' },
      legend: { bottom: 0 },
      grid: { left: 48, right: 16, top: 24, bottom: 48 },
      xAxis: { type: 'category', data: rows.map((row) => String(row.year)) },
      yAxis: { type: 'value', name: 'Indeks' },
      series: [
        {
          name: 'CV',
          type: 'line',
          data: rows.map((row) => row.cv),
          lineStyle: { width: 3, color: '#0f766e' },
          itemStyle: { color: '#0f766e' },
        },
        {
          name: 'Gini',
          type: 'line',
          data: rows.map((row) => row.gini),
          lineStyle: { width: 3, color: '#7c3aed' },
          itemStyle: { color: '#7c3aed' },
        },
        {
          name: 'P90/P10',
          type: 'line',
          data: rows.map((row) => row.p90_p10),
          lineStyle: { type: 'dashed', color: '#b45309' },
          itemStyle: { color: '#b45309' },
        },
      ],
    }),
    [rows],
  )

  if (query.isLoading) return <LoadingState />
  if (query.isError) return <ErrorState message={query.error.message} />

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Ketimpangan</p>
        <h1 className="mt-1 text-2xl font-bold">Median turun, jarak antardaerah melebar</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          CV, Gini, dan rasio P90/P10 mengukur sebaran relatif antarkabupaten/kota.
          Ketiganya naik dari 2019 ke 2024 meskipun median provinsi turun.
        </p>
      </header>
      <InsightChart
        title="Ketimpangan relatif stunting naik (2019–2024)"
        subtitle="CV, Gini, dan P90/P10 per tahun; n=27 kab/kota."
        note="Gini pada n kecil cenderung bias; gunakan bersama CV dan rasio persentil."
        option={option}
      >
        <table className="min-w-full text-left text-xs">
          <thead>
            <tr>
              <th className="p-2">Tahun</th>
              <th className="p-2">n</th>
              <th className="p-2">CV</th>
              <th className="p-2">Gini</th>
              <th className="p-2">P90/P10</th>
              <th className="p-2">Rentang</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.year} className="border-t border-slate-100">
                <td className="p-2">{row.year}</td>
                <td className="p-2">{row.n}</td>
                <td className="p-2">{formatNumber(row.cv)}</td>
                <td className="p-2">{formatNumber(row.gini)}</td>
                <td className="p-2">{formatNumber(row.p90_p10)}</td>
                <td className="p-2">{formatNumber(row.range)} pp</td>
              </tr>
            ))}
          </tbody>
        </table>
      </InsightChart>
    </div>
  )
}
