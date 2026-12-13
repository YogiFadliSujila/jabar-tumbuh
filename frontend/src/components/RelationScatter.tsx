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
  residualThreshold?: number
}

type ResidualPoint = RelationPoint & {
  residual: number
  z: number
}

export default function RelationScatter({
  data,
  title,
  subtitle,
  note,
  xLabel,
  yLabel,
  year,
  residualThreshold = 1.5,
}: Props) {
  const stats = useMemo(() => {
    if (data.length === 0) {
      return { slope: 0, intercept: 0, minX: 0, maxX: 0, points: [] as ResidualPoint[] }
    }
    const xValues = data.map((row) => row.x)
    const yValues = data.map((row) => row.y)
    const xMean = xValues.reduce((sum, value) => sum + value, 0) / data.length
    const yMean = yValues.reduce((sum, value) => sum + value, 0) / data.length
    const covariance =
      data.reduce((sum, row) => sum + (row.x - xMean) * (row.y - yMean), 0) / data.length
    const variance =
      data.reduce((sum, row) => sum + (row.x - xMean) ** 2, 0) / data.length
    const slope = variance ? covariance / variance : 0
    const intercept = yMean - slope * xMean
    const residuals = data.map((row) => row.y - (intercept + slope * row.x))
    const residualMean = residuals.reduce((sum, value) => sum + value, 0) / data.length
    const residualVariance =
      residuals.reduce((sum, value) => sum + (value - residualMean) ** 2, 0) /
      Math.max(data.length - 1, 1)
    const residualSd = Math.sqrt(residualVariance)
    const points = data.map((row, index) => ({
      ...row,
      residual: residuals[index],
      z: residualSd ? (residuals[index] - residualMean) / residualSd : 0,
    }))
    return {
      slope,
      intercept,
      minX: Math.min(...xValues),
      maxX: Math.max(...xValues),
      points,
    }
  }, [data])

  const option = useMemo<EChartsOption>(
    () => ({
      tooltip: {
        formatter: (params: unknown) => {
          const point = params as {
            data?: { name?: string; value?: number[]; z?: number }
          }
          const value = point.data?.value ?? []
          const z = point.data?.z ?? 0
          const pattern =
            Math.abs(z) >= residualThreshold
              ? `<br/>Menyimpang dari pola (z ${z > 0 ? '+' : ''}${formatNumber(z)})`
              : ''
          return `${point.data?.name ?? ''}<br/>${xLabel}: ${formatNumber(value[0])}%<br/>${yLabel}: ${formatNumber(value[1])}%${pattern}`
        },
      },
      grid: { left: 56, right: 24, top: 24, bottom: 56 },
      xAxis: { type: 'value', name: xLabel, axisLabel: { formatter: '{value}%' } },
      yAxis: { type: 'value', name: yLabel, axisLabel: { formatter: '{value}%' } },
      series: [
        {
          type: 'scatter',
          data: stats.points.map((row) => {
            const outlier = Math.abs(row.z) >= residualThreshold
            return {
              name: row.region_name,
              value: [row.x, row.y],
              z: row.z,
              symbolSize: outlier ? 13 : 9,
              itemStyle: {
                color: outlier ? '#b45309' : 'rgba(15, 118, 110, 0.7)',
                borderColor: outlier ? '#7c2d12' : 'transparent',
                borderWidth: outlier ? 1 : 0,
              },
              label: outlier
                ? {
                    show: true,
                    formatter: row.region_name.replace('KABUPATEN ', 'Kab. ').replace('KOTA ', 'Kota '),
                    position: 'top' as const,
                    fontSize: 9,
                    color: '#7c2d12',
                  }
                : undefined,
            }
          }),
        },
        {
          type: 'line',
          data: [
            [stats.minX, stats.intercept + stats.slope * stats.minX],
            [stats.maxX, stats.intercept + stats.slope * stats.maxX],
          ],
          symbol: 'none',
          lineStyle: { type: 'dashed', color: '#b45309', width: 2 },
          tooltip: { show: false },
        },
      ],
    }),
    [stats, xLabel, yLabel, residualThreshold],
  )

  const sorted = useMemo(
    () => [...stats.points].sort((a, b) => Math.abs(b.z) - Math.abs(a.z)),
    [stats.points],
  )

  return (
    <InsightChart
      title={title}
      subtitle={`${subtitle ?? ''} (${year})`.trim()}
      note={note}
      option={option}
    >
      <p className="mb-2 text-xs text-slate-500">
        Titik oranye: |z residual| ≥ {residualThreshold.toString().replace('.', ',')}. Urutan
        tabel dari penyimpangan terbesar; z positif berarti stunting lebih tinggi dari pola.
      </p>
      <table className="min-w-full text-left text-xs">
        <thead>
          <tr>
            <th className="p-2">Wilayah</th>
            <th className="p-2">{xLabel}</th>
            <th className="p-2">{yLabel}</th>
            <th className="p-2">z residual</th>
            <th className="p-2">Pola</th>
          </tr>
        </thead>
        <tbody>
          {sorted.map((row) => {
            const outlier = Math.abs(row.z) >= residualThreshold
            return (
              <tr key={row.region_code} className="border-t border-slate-100">
                <td className="p-2">{row.region_name}</td>
                <td className="p-2">{formatNumber(row.x)}%</td>
                <td className="p-2">{formatNumber(row.y)}%</td>
                <td className="p-2">
                  {row.z > 0 ? '+' : ''}
                  {formatNumber(row.z)}
                </td>
                <td className="p-2">
                  {outlier ? (
                    <span className="rounded-full border border-amber-300 bg-amber-50 px-2 py-0.5 text-[11px] text-amber-900">
                      {row.z > 0 ? 'Stunting di atas pola' : 'Stunting di bawah pola'}
                    </span>
                  ) : (
                    <span className="text-slate-400">Sejalan</span>
                  )}
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </InsightChart>
  )
}
