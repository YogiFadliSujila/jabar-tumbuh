import { useMemo } from 'react'
import type { EChartsOption } from 'echarts'
import { formatNumber } from '../api/client'
import InsightChart from './InsightChart'
import SeriesBreakBadge from './SeriesBreakBadge'

export type DumbbellRow = {
  region_name: string
  from_pct: number
  to_pct: number
  change_pp: number
  series_break_year?: number | null
  series_break_years?: number[]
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
          const breakNote = Number(value[4]) === 1 ? '<br/>Patahan deret di periode ini' : ''
          return [
            point.data?.name ?? '',
            `${fromLabel}: ${formatNumber(value[1])}%`,
            `${toLabel}: ${formatNumber(value[2])}%`,
            `Perubahan: ${formatNumber(value[3])} pp`,
          ].join('<br/>') + breakNote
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
            value: [
              index,
              row.from_pct,
              row.to_pct,
              row.change_pp,
              row.series_break_years?.length ? 1 : 0,
            ],
          })),
          renderItem: (_params, api) => {
            const y = api.coord([0, api.value(0)])[1]
            const start = api.coord([api.value(1), api.value(0)])
            const end = api.coord([api.value(2), api.value(0)])
            const improving = Number(api.value(3)) <= 0
            const hasBreak = Number(api.value(4)) === 1
            const color = improving ? '#0f766e' : '#b91c1c'
            return {
              type: 'group',
              children: [
                {
                  type: 'line',
                  shape: { x1: start[0], y1: y, x2: end[0], y2: y },
                  style: {
                    stroke: hasBreak ? '#b45309' : '#cbd5e1',
                    lineWidth: 3,
                    lineDash: hasBreak ? [4, 3] : undefined,
                  },
                },
                {
                  type: 'circle',
                  shape: { cx: start[0], cy: y, r: 4 },
                  style: { fill: '#94a3b8' },
                },
                {
                  type: 'circle',
                  shape: { cx: end[0], cy: y, r: hasBreak ? 6 : 5 },
                  style: {
                    fill: hasBreak ? '#fff7ed' : color,
                    stroke: hasBreak ? '#b45309' : color,
                    lineWidth: hasBreak ? 2 : 0,
                  },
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
            <th className="p-2">Catatan</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.region_name} className="border-t border-slate-100">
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
  )
}
