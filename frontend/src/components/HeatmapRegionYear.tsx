import { useMemo } from 'react'
import type { EChartsOption } from 'echarts'
import { formatNumber } from '../api/client'
import InsightChart from './InsightChart'
import { EmptyState } from './State'

export type HeatmapRow = {
  region_code: number
  region_name: string
  year: number
  value: number | null
  flags: string[]
}

type Props = {
  data: HeatmapRow[]
  title: string
  subtitle?: string
  note?: string
}

export default function HeatmapRegionYear({ data, title, subtitle, note }: Props) {
  const years = useMemo(
    () => [...new Set(data.map((row) => row.year))].sort((a, b) => a - b),
    [data],
  )
  const regions = useMemo(
    () =>
      [...new Map(data.map((row) => [row.region_code, row.region_name])).entries()]
        .sort((a, b) => a[1].localeCompare(b[1], 'id'))
        .map(([, name]) => name),
    [data],
  )

  const option = useMemo<EChartsOption>(() => {
    const values = data
      .filter((row) => row.value !== null && !row.flags.includes('suspect_zero'))
      .map((row) => [years.indexOf(row.year), regions.indexOf(row.region_name), row.value ?? 0])
    return {
      tooltip: {
        formatter: (params: unknown) => {
          const point = params as { value?: number[] }
          const value = point.value ?? []
          return `${regions[value[1]] ?? ''} ${years[value[0]] ?? ''}<br/>${formatNumber(value[2])}%`
        },
      },
      grid: { left: 170, right: 24, top: 24, bottom: 80 },
      xAxis: { type: 'category', data: years.map(String), splitArea: { show: true } },
      yAxis: {
        type: 'category',
        data: regions,
        axisLabel: { width: 150, overflow: 'truncate' },
        splitArea: { show: true },
      },
      visualMap: {
        min: 0,
        max: Math.max(...values.map((value) => value[2]), 1),
        calculable: true,
        orient: 'horizontal',
        left: 'center',
        bottom: 8,
        inRange: { color: ['#ecfeff', '#5eead4', '#0f766e', '#134e4a'] },
      },
      series: [
        {
          type: 'heatmap',
          data: values,
          label: { show: false },
          emphasis: { itemStyle: { borderColor: '#0f172a', borderWidth: 1 } },
        },
      ],
    }
  }, [data, regions, years])

  if (!data.length) return <EmptyState message="Data heatmap tidak tersedia." />

  return (
    <InsightChart title={title} subtitle={subtitle} note={note} option={option}>
      <table className="min-w-full text-left text-xs">
        <thead>
          <tr>
            <th className="p-2">Wilayah</th>
            {years.map((year) => (
              <th key={year} className="p-2">
                {year}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {regions.map((region) => (
            <tr key={region} className="border-t border-slate-100">
              <td className="p-2">{region}</td>
              {years.map((year) => {
                const row = data.find(
                  (item) => item.region_name === region && item.year === year,
                )
                const unavailable = !row || row.value === null || row.flags.includes('suspect_zero')
                return (
                  <td key={year} className="p-2">
                    {unavailable ? '—' : `${formatNumber(row.value)}%`}
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </InsightChart>
  )
}
