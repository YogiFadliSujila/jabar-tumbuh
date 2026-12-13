import { useMemo } from 'react'
import type { EChartsOption } from 'echarts'
import { formatNumber } from '../api/client'
import InsightChart from './InsightChart'

export type DumbbellRow = {
  region_name: string
  from_pct: number
  to_pct: number
  change_pp: number
}

type Props = {
  data: DumbbellRow[]
  title: string
  subtitle?: string
  note?: string
  fromLabel: string
  toLabel: string
  limit?: number
}

export default function ChangeDumbbell({
  data,
  title,
  subtitle,
  note,
  fromLabel,
  toLabel,
  limit = 12,
}: Props) {
  const rows = useMemo(() => {
    const sorted = [...data].sort((a, b) => a.change_pp - b.change_pp)
    if (sorted.length <= limit) return sorted
    const half = Math.floor(limit / 2)
    return [...sorted.slice(0, half), ...sorted.slice(-half)]
  }, [data, limit])

  const option = useMemo<EChartsOption>(
    () => ({
      tooltip: {
        trigger: 'item',
        formatter: (params: unknown) => {
          const point = params as { data?: { value?: number[]; name?: string } }
          const value = point.data?.value ?? []
          return [
            point.data?.name ?? '',
            `${fromLabel}: ${formatNumber(value[1])}%`,
            `${toLabel}: ${formatNumber(value[2])}%`,
            `Perubahan: ${formatNumber(value[3])} pp`,
          ].join('<br/>')
        },
      },
      grid: { left: 170, right: 32, top: 24, bottom: 32 },
      xAxis: { type: 'value', name: 'Persen' },
      yAxis: {
        type: 'category',
        data: rows.map((row) => row.region_name),
        axisLabel: { width: 150, overflow: 'truncate' },
      },
      series: [
        {
          type: 'custom',
          data: rows.map((row, index) => ({
            name: row.region_name,
            value: [index, row.from_pct, row.to_pct, row.change_pp],
          })),
          renderItem: (_params, api) => {
            const y = api.coord([0, api.value(0)])[1]
            const start = api.coord([api.value(1), api.value(0)])
            const end = api.coord([api.value(2), api.value(0)])
            const improving = Number(api.value(3)) <= 0
            const color = improving ? '#0f766e' : '#b91c1c'
            return {
              type: 'group',
              children: [
                {
                  type: 'line',
                  shape: { x1: start[0], y1: y, x2: end[0], y2: y },
                  style: { stroke: '#cbd5e1', lineWidth: 3 },
                },
                {
                  type: 'circle',
                  shape: { cx: start[0], cy: y, r: 4 },
                  style: { fill: '#94a3b8' },
                },
                {
                  type: 'circle',
                  shape: { cx: end[0], cy: y, r: 5 },
                  style: { fill: color },
                },
              ],
            }
          },
        },
      ],
    }),
    [rows, fromLabel, toLabel],
  )

  return (
    <InsightChart title={title} subtitle={subtitle} note={note} option={option}>
      <table className="min-w-full text-left text-xs">
        <thead>
          <tr>
            <th className="p-2">Wilayah</th>
            <th className="p-2">{fromLabel}</th>
            <th className="p-2">{toLabel}</th>
            <th className="p-2">Perubahan</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.region_name} className="border-t border-slate-100">
              <td className="p-2">{row.region_name}</td>
              <td className="p-2">{formatNumber(row.from_pct)}%</td>
              <td className="p-2">{formatNumber(row.to_pct)}%</td>
              <td className="p-2">{formatNumber(row.change_pp)} pp</td>
            </tr>
          ))}
        </tbody>
      </table>
    </InsightChart>
  )
}
