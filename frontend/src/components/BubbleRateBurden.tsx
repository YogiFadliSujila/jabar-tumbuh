import { useMemo } from 'react'
import type { EChartsOption } from 'echarts'
import { formatNumber, type BurdenRow } from '../api/client'
import InsightChart from './InsightChart'

type Props = {
  data: BurdenRow[]
  year: number
  title: string
  subtitle?: string
  note?: string
}

export default function BubbleRateBurden({ data, year, title, subtitle, note }: Props) {
  const option = useMemo<EChartsOption>(() => {
    const maxCount = Math.max(...data.map((row) => row.stunting_count), 1)
    return {
      tooltip: {
        formatter: (params: unknown) => {
          const point = params as { data?: { name?: string; value?: number[] } }
          const value = point.data?.value ?? []
          return `${point.data?.name ?? ''}<br/>Stunting: ${formatNumber(value[1])}%<br/>Jumlah: ${formatNumber(value[2], 0)}`
        },
      },
      grid: { left: 56, right: 24, top: 24, bottom: 56 },
      xAxis: { type: 'value', name: 'Persen stunting', axisLabel: { formatter: '{value}%' } },
      yAxis: { type: 'value', name: 'Jumlah kasus' },
      series: [
        {
          type: 'scatter',
          data: data.map((row) => ({
            name: row.region_name,
            value: [row.pct, row.stunting_count, row.stunting_count],
            symbolSize: 10 + 34 * Math.sqrt(row.stunting_count / maxCount),
          })),
          itemStyle: { color: 'rgba(15, 118, 110, 0.65)' },
          label: { show: false },
          emphasis: { label: { show: true, formatter: '{b}', position: 'top' } },
        },
      ],
    }
  }, [data])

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
            <th className="p-2">Persen</th>
            <th className="p-2">Jumlah</th>
          </tr>
        </thead>
        <tbody>
          {[...data]
            .sort((a, b) => b.stunting_count - a.stunting_count)
            .map((row) => (
              <tr key={row.region_code} className="border-t border-slate-100">
                <td className="p-2">{row.region_name}</td>
                <td className="p-2">{formatNumber(row.pct)}%</td>
                <td className="p-2">{formatNumber(row.stunting_count, 0)}</td>
              </tr>
            ))}
        </tbody>
      </table>
    </InsightChart>
  )
}
