import { useMemo } from 'react'
import type { EChartsOption } from 'echarts'
import { formatNumber, type InequalityRow } from '../api/client'
import InsightChart from './InsightChart'

type Props = {
  data: InequalityRow[]
  title: string
  subtitle?: string
  note?: string
}

export default function InequalityChart({ data, title, subtitle, note }: Props) {
  const option = useMemo<EChartsOption>(
    () => ({
      tooltip: { trigger: 'axis' },
      legend: { bottom: 0 },
      grid: { left: 48, right: 16, top: 24, bottom: 48 },
      xAxis: { type: 'category', data: data.map((row) => String(row.year)) },
      yAxis: { type: 'value', name: 'Indeks' },
      series: [
        {
          name: 'CV',
          type: 'line',
          data: data.map((row) => row.cv),
          lineStyle: { width: 3, color: '#0f766e' },
          itemStyle: { color: '#0f766e' },
        },
        {
          name: 'Gini',
          type: 'line',
          data: data.map((row) => row.gini),
          lineStyle: { width: 3, color: '#7c3aed' },
          itemStyle: { color: '#7c3aed' },
        },
        {
          name: 'P90/P10',
          type: 'line',
          data: data.map((row) => row.p90_p10),
          lineStyle: { type: 'dashed', color: '#b45309' },
          itemStyle: { color: '#b45309' },
        },
      ],
    }),
    [data],
  )

  return (
    <InsightChart title={title} subtitle={subtitle} note={note} option={option}>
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
          {data.map((row) => (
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
  )
}
