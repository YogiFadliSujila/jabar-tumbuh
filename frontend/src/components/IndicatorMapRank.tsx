import { useEffect, useMemo, useState } from 'react'
import * as echarts from 'echarts'
import type { EChartsOption } from 'echarts'
import { formatNumber } from '../api/client'
import InsightChart from './InsightChart'
import SeriesBreakBadge from './SeriesBreakBadge'
import { LoadingState } from './State'

export type MapRankRow = {
  region_code: number
  region_name: string
  value: number | null
  raw_value?: number | null
  flags: string[]
  usable?: boolean
  series_break_year?: number | null
}

type Props = {
  rows: MapRankRow[]
  title: string
  subtitle?: string
  note?: string
  year: number
  unit?: string
  flags?: Record<string, number>
}

export default function IndicatorMapRank({
  rows,
  title,
  subtitle,
  note,
  year,
  unit = '%',
  flags,
}: Props) {
  const [mapReady, setMapReady] = useState(false)

  useEffect(() => {
    let cancelled = false
    fetch('/geojson/jabar-kabkota.geojson')
      .then((response) => response.json())
      .then((geojson) => {
        if (cancelled) return
        echarts.registerMap('jabar-kabkota', geojson as never)
        setMapReady(true)
      })
      .catch(() => setMapReady(false))
    return () => {
      cancelled = true
    }
  }, [])

  const ranked = useMemo(
    () => [...rows].sort((a, b) => (b.value ?? -Infinity) - (a.value ?? -Infinity)),
    [rows],
  )

  const option = useMemo<EChartsOption>(() => {
    const available = rows.filter((row) => row.value !== null)
    const max = Math.max(...available.map((row) => row.value ?? 0), 1)
    return {
      tooltip: {
        formatter: (params: unknown) => {
          const point = params as { name?: string; value?: number }
          const row = rows.find((item) => String(item.region_code) === point.name)
          const value =
            row?.value === null || row?.value === undefined
              ? 'tidak tersedia'
              : `${formatNumber(row.value)}${unit}`
          const breakNote = row?.series_break_year
            ? `<br/>Patahan deret ${row.series_break_year}: level setelah patahan`
            : ''
          return `${row?.region_name ?? point.name ?? '—'}<br/>${value}${breakNote}`
        },
      },
      visualMap: {
        min: 0,
        max,
        left: 8,
        bottom: 8,
        text: ['Tinggi', 'Rendah'],
        calculable: true,
        inRange: { color: ['#ecfeff', '#5eead4', '#0f766e', '#134e4a'] },
      },
      series: [
        {
          type: 'map',
          map: 'jabar-kabkota',
          roam: false,
          selectedMode: false,
          data: available.map((row) => ({
            name: String(row.region_code),
            value: row.value ?? 0,
            itemStyle: row.series_break_year
              ? { borderColor: '#b45309', borderWidth: 1.6 }
              : undefined,
          })),
          label: { show: false },
          emphasis: { label: { show: true, fontSize: 10 } },
          itemStyle: { borderColor: '#ffffff', borderWidth: 0.8, areaColor: '#e2e8f0' },
        },
      ],
    }
  }, [rows, unit])

  if (!mapReady) return <LoadingState label="Menyiapkan batas wilayah…" />

  return (
    <InsightChart
      title={title}
      subtitle={`${subtitle ?? ''} (${year})`.trim()}
      note={note}
      flags={flags}
      option={option}
    >
      <table className="min-w-full text-left text-xs">
        <thead>
          <tr>
            <th className="p-2">Peringkat</th>
            <th className="p-2">Wilayah</th>
            <th className="p-2">Nilai</th>
            <th className="p-2">Status</th>
          </tr>
        </thead>
        <tbody>
          {ranked.map((row, index) => (
            <tr key={row.region_code} className="border-t border-slate-100">
              <td className="p-2">{index + 1}</td>
              <td className="p-2">{row.region_name}</td>
              <td className="p-2">
                {row.value === null ? 'Tidak tersedia' : `${formatNumber(row.value)}${unit}`}
              </td>
              <td className="p-2">
                <div className="flex flex-wrap items-center gap-1">
                  <SeriesBreakBadge years={row.series_break_year} />
                  {row.flags.length > 0 && (
                    <span className="text-slate-500">
                      {row.flags.filter((flag) => flag !== 'series_break').join(', ')}
                    </span>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </InsightChart>
  )
}
