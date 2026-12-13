import { useMemo } from 'react'
import type { EChartsOption } from 'echarts'
import { formatNumber, type TrendPoint } from '../api/client'
import InsightChart from './InsightChart'

type Series = {
  name: string
  data: TrendPoint[]
}

type Props = {
  series: Series[]
  title: string
  subtitle?: string
  note?: string
  unit?: string
}

export default function MultiTrend({ series, title, subtitle, note, unit = '%' }: Props) {
  const years = useMemo(
    () => [...new Set(series.flatMap((item) => item.data.map((point) => point.year)))].sort(),
    [series],
  )
  const option = useMemo<EChartsOption>(
    () => ({
      tooltip: { trigger: 'axis' },
      legend: { bottom: 0 },
      grid: { left: 48, right: 16, top: 24, bottom: 48 },
      xAxis: { type: 'category', data: years.map(String) },
      yAxis: { type: 'value', name: unit, axisLabel: { formatter: `{value}${unit}` } },
      series: series.map((item) => ({
        name: item.name,
        type: 'line',
        data: years.map((year) => item.data.find((point) => point.year === year)?.median ?? null),
        connectNulls: false,
        symbolSize: 6,
      })),
    }),
    [series, unit, years],
  )

  return (
    <InsightChart title={title} subtitle={subtitle} note={note} option={option}>
      <table className="min-w-full text-left text-xs">
        <thead>
          <tr>
            <th className="p-2">Kategori</th>
            {years.map((year) => (
              <th key={year} className="p-2">
                {year}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {series.map((item) => (
            <tr key={item.name} className="border-t border-slate-100">
              <td className="p-2">{item.name}</td>
              {years.map((year) => (
                <td key={year} className="p-2">
                  {formatNumber(item.data.find((point) => point.year === year)?.median)}
                  {unit}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </InsightChart>
  )
}
