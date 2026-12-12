import { useEffect, useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import * as echarts from 'echarts'
import type { EChartsOption } from 'echarts'
import { apiGet, formatNumber, type TrendPoint } from '../api/client'
import InsightChart from '../components/InsightChart'
import { EmptyState, ErrorState, LoadingState } from '../components/State'

type MapRow = {
  region_code: number
  region_name: string
  value: number | null
  flags: string[]
}

export default function MapTrend() {
  const [mapReady, setMapReady] = useState(false)
  const mapQuery = useQuery({
    queryKey: ['map', 'stunting_pct', 2024],
    queryFn: () => apiGet<MapRow[]>('/api/v1/indicators/stunting_pct/map', { year: 2024 }),
  })
  const trendQuery = useQuery({
    queryKey: ['trend', 'stunting_pct'],
    queryFn: () => apiGet<TrendPoint[]>('/api/v1/indicators/stunting_pct/trend'),
  })
  const rows = useMemo(() => mapQuery.data?.data ?? [], [mapQuery.data])
  const trend = useMemo(() => trendQuery.data?.data ?? [], [trendQuery.data])
  const names = useMemo(
    () => Object.fromEntries(rows.map((row) => [String(row.region_code), row.region_name])),
    [rows],
  )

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

  const mapOption = useMemo<EChartsOption>(() => {
    const values = rows.map((row) => row.value ?? 0)
    const max = Math.max(...values, 1)
    return {
      tooltip: {
        formatter: (params: unknown) => {
          const point = params as { name?: string; value?: number }
          const name = point.name ? (names[point.name] ?? point.name) : '—'
          const value = typeof point.value === 'number' ? `${point.value.toFixed(2)}%` : '—'
          return `${name}<br/>Stunting: ${value}`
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
          data: rows
            .filter((row) => row.value !== null)
            .map((row) => ({ name: String(row.region_code), value: row.value ?? 0 })),
          label: { show: false },
          emphasis: { label: { show: true, fontSize: 10 } },
          itemStyle: { borderColor: '#ffffff', borderWidth: 0.8 },
        },
      ],
    }
  }, [rows, names])

  const trendOption = useMemo<EChartsOption>(
    () => ({
      tooltip: { trigger: 'axis' },
      grid: { left: 48, right: 16, top: 24, bottom: 32 },
      xAxis: { type: 'category', data: trend.map((point) => String(point.year)) },
      yAxis: { type: 'value', name: 'Persen', axisLabel: { formatter: '{value}%' } },
      series: [
        {
          type: 'line',
          data: trend.map((point) => point.median),
          lineStyle: { width: 3, color: '#0f766e' },
          itemStyle: { color: '#0f766e' },
        },
      ],
    }),
    [trend],
  )

  if (mapQuery.isLoading || trendQuery.isLoading) return <LoadingState />
  if (mapQuery.isError || trendQuery.isError) {
    return (
      <ErrorState
        message={(mapQuery.error ?? trendQuery.error)?.message ?? 'Kesalahan tidak diketahui'}
      />
    )
  }
  if (!rows.length) return <EmptyState message="Data peta 2024 tidak tersedia." />

  const ranked = [...rows].sort((a, b) => (b.value ?? 0) - (a.value ?? 0))

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Peta & tren</p>
        <h1 className="mt-1 text-2xl font-bold">Sebaran stunting 2024</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Peta koroplet memakai batas kabupaten/kota BIG dan nilai resmi 2024. Warna
          menunjukkan persentase; daftar peringkat membantu membaca wilayah yang berdekatan.
        </p>
      </header>

      {mapReady ? (
        <InsightChart
          title="Kota Tasikmalaya dan Kabupaten Garut berada di ujung atas sebaran 2024"
          subtitle="Koroplet persentase stunting 2024; batas administrasi BIG (visualisasi, bukan batas hukum)."
          note="Klik/arahkan untuk nilai; angka lengkap ada di tabel peringkat."
          flags={mapQuery.data?.meta.flags}
          option={mapOption}
        >
          <table className="min-w-full text-left text-xs">
            <thead>
              <tr>
                <th className="p-2">Peringkat</th>
                <th className="p-2">Wilayah</th>
                <th className="p-2">Stunting</th>
              </tr>
            </thead>
            <tbody>
              {ranked.map((row, index) => (
                <tr key={row.region_code} className="border-t border-slate-100">
                  <td className="p-2">{index + 1}</td>
                  <td className="p-2">{row.region_name}</td>
                  <td className="p-2">{formatNumber(row.value)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </InsightChart>
      ) : (
        <LoadingState label="Menyiapkan batas wilayah…" />
      )}

      <InsightChart
        title="Median stunting provinsi turun 2019–2024"
        subtitle="Median 27 kab/kota per tahun; Q1/Q3 tersedia di halaman Ringkasan."
        note="Baca bersama INS-001/INS-002: median turun, ketimpangan melebar."
        option={trendOption}
      >
        <table className="min-w-full text-left text-xs">
          <thead>
            <tr>
              <th className="p-2">Tahun</th>
              <th className="p-2">Median</th>
            </tr>
          </thead>
          <tbody>
            {trend.map((row) => (
              <tr key={row.year} className="border-t border-slate-100">
                <td className="p-2">{row.year}</td>
                <td className="p-2">{formatNumber(row.median)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </InsightChart>
    </div>
  )
}
