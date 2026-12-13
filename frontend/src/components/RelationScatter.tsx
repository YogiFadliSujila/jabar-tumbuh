import { useMemo } from 'react'
import type { EChartsOption } from 'echarts'
import { formatNumber } from '../api/client'
import InsightChart from './InsightChart'

export type RelationPoint = {
  region_code: number
  region_name: string
  x: number
  y: number
}

type Props = {
  data: RelationPoint[]
  title: string
  subtitle?: string
  note?: string
  xLabel: string
  yLabel: string
  year: number
}

export default function RelationScatter({
  data,
  title,
  subtitle,
  note,
  xLabel,
  yLabel,
  year,
}: Props) {
  const option = useMemo<EChartsOption>(() => {
    const xValues = data.map((row) => row.x)
    const yValues = data.map((row) => row.y)
    const xMean = xValues.reduce((sum, value) => sum + value, 0) / Math.max(data.length, 1)
    const yMean = yValues.reduce((sum, value) => sum + value, 0) / Math.max(data.length, 1)
    const covariance =
      data.reduce((sum, row) => sum + (row.x - xMean) * (row.y - yMean), 0) /
      Math.max(data.length, 1)
    const variance =
      data.reduce((sum, row) => sum + (row.x - xMean) ** 2, 0) / Math.max(data.length, 1)
    const slope = variance ? covariance / variance : 0
    const intercept = yMean - slope * xMean
    const minX = Math.min(...xValues)
    const maxX = Math.max(...xValues)
    return {
      tooltip: {
        formatter: (params: unknown) => {
          const point = params as { data?: { name?: string; value?: number[] } }
          const value = point.data?.value ?? []
          return `${point.data?.name ?? ''}<br/>${xLabel}: ${formatNumber(value[0])}%<br/>${yLabel}: ${formatNumber(value[1])}%`
        },
      },
      grid: { left: 56, right: 24, top: 24, bottom: 56 },
      xAxis: { type: 'value', name: xLabel, axisLabel: { formatter: '{value}%' } },
      yAxis: { type: 'value', name: yLabel, axisLabel: { formatter: '{value}%' } },
      series: [
        {
          type: 'scatter',
          data: data.map((row) => ({ name: row.region_name, value: [row.x, row.y] })),
          symbolSize: 9,
          itemStyle: { color: 'rgba(15, 118, 110, 0.7)' },
        },
        {
          type: 'line',
          data: [
            [minX, intercept + slope * minX],
            [maxX, intercept + slope * maxX],
          ],
          symbol: 'none',
          lineStyle: { type: 'dashed', color: '#b45309', width: 2 },
          tooltip: { show: false },
        },
      ],
    }
  }, [data, xLabel, yLabel])

  return (
    <InsightChart
      title={title}
      subtitle={`${subtitle ?? ''} (${year})`.trim()}
      note={note}
      option={option}
    >
      <table className="min-w-full text-left text-xs">
        <thead>
          <tr>
            <th className="p-2">Wilayah</th>
            <th className="p-2">{xLabel}</th>
            <th className="p-2">{yLabel}</th>
          </tr>
        </thead>
        <tbody>
          {data.map((row) => (
            <tr key={row.region_code} className="border-t border-slate-100">
              <td className="p-2">{row.region_name}</td>
              <td className="p-2">{formatNumber(row.x)}%</td>
              <td className="p-2">{formatNumber(row.y)}%</td>
            </tr>
          ))}
        </tbody>
      </table>
    </InsightChart>
  )
}
