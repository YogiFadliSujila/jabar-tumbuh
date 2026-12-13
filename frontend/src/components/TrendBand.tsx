import { useMemo } from 'react'
import type { EChartsOption } from 'echarts'
import { formatNumber, type TrendPoint } from '../api/client'
import InsightChart from './InsightChart'

type Props = {
  data: TrendPoint[]
  title: string
  subtitle?: string
  note?: string
  flags?: Record<string, number>
}

export default function TrendBand({ data, title, subtitle, note, flags }: Props) {
  const option = useMemo<EChartsOption>(
    () => ({
      tooltip: { trigger: 'axis' },
      grid: { left: 48, right: 16, top: 24, bottom: 48 },
      xAxis: { type: 'category', data: data.map((point) => String(point.year)) },
      yAxis: { type: 'value', name: 'Persen', axisLabel: { formatter: '{value}%' } },
      series: [
        {
          name: 'IQR',
          type: 'custom',
          silent: true,
          z: 0,
          data: data.map((point, index) => [index, point.q1, point.q3]),
          renderItem: (_params, api) => {
            const lower = api.coord([api.value(0), api.value(1)])
            const upper = api.coord([api.value(0), api.value(2)])
            return {
              type: 'rect',
              shape: {
                x: lower[0] - 5,
                y: upper[1],
                width: 10,
                height: Math.max(0, lower[1] - upper[1]),
              },
              style: { fill: 'rgba(15, 118, 110, 0.16)' },
            }
          },
        },
        {
          name: 'Median',
          type: 'line',
          data: data.map((point) => point.median),
          symbolSize: 7,
          lineStyle: { width: 3, color: '#0f766e' },
          itemStyle: { color: '#0f766e' },
          z: 2,
        },
      ],
    }),
    [data],
  )

  return (
    <InsightChart title={title} subtitle={subtitle} note={note} flags={flags} option={option}>
      <table className="min-w-full text-left text-xs">
        <thead>
          <tr>
            <th className="p-2">Tahun</th>
            <th className="p-2">n</th>
            <th className="p-2">n total</th>
            <th className="p-2">Median</th>
            <th className="p-2">Q1</th>
            <th className="p-2">Q3</th>
          </tr>
        </thead>
        <tbody>
          {data.map((row) => (
            <tr key={row.year} className="border-t border-slate-100">
              <td className="p-2">{row.year}</td>
              <td className="p-2">{row.n}</td>
              <td className="p-2">{row.n_total ?? row.n}</td>
              <td className="p-2">{formatNumber(row.median)}%</td>
              <td className="p-2">{formatNumber(row.q1)}%</td>
              <td className="p-2">{formatNumber(row.q3)}%</td>
            </tr>
          ))}
        </tbody>
      </table>
    </InsightChart>
  )
}
