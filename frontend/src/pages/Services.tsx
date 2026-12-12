import { useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import type { EChartsOption } from 'echarts'
import { apiGet, formatNumber } from '../api/client'
import InsightChart from '../components/InsightChart'
import { ErrorState, LoadingState } from '../components/State'

type BurdenRow = {
  region_code: number
  region_name: string
  pct: number
  stunting_count: number
}

type CascadeRow = {
  region_code: number
  region_name: string
  K1: number
  K4: number
  K6: number
  gap_k1_k4: number | null
  gap_k4_k6: number | null
}

type FeRow = {
  region_code: number
  region_name: string
  tablet_type: string
  coverage: number
  flags: string[]
}

export default function Services() {
  const burdenQuery = useQuery({
    queryKey: ['burden-vs-rate', 2024],
    queryFn: () => apiGet<BurdenRow[]>('/api/v1/analytics/burden-vs-rate', { year: 2024 }),
  })
  const cascadeQuery = useQuery({
    queryKey: ['service-cascade', 2024],
    queryFn: () => apiGet<CascadeRow[]>('/api/v1/analytics/service-cascade', { year: 2024 }),
  })
  const feQuery = useQuery({
    queryKey: ['fe-coverage', 2018],
    queryFn: () => apiGet<FeRow[]>('/api/v1/analytics/fe-coverage', { year: 2018 }),
  })

  const burden = useMemo(() => burdenQuery.data?.data ?? [], [burdenQuery.data])
  const cascade = useMemo(() => cascadeQuery.data?.data ?? [], [cascadeQuery.data])
  const fe = useMemo(() => feQuery.data?.data ?? [], [feQuery.data])

  const burdenOption = useMemo<EChartsOption>(() => {
    const top = [...burden].sort((a, b) => b.pct - a.pct).slice(0, 10)
    return {
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: 160, right: 24, top: 16, bottom: 32 },
      xAxis: { type: 'value', name: 'Persen' },
      yAxis: { type: 'category', data: top.map((row) => row.region_name) },
      series: [{ type: 'bar', data: top.map((row) => row.pct), itemStyle: { color: '#0f766e' } }],
    }
  }, [burden])

  const cascadeOption = useMemo<EChartsOption>(() => {
    const top = [...cascade]
      .filter((row) => row.gap_k1_k4 !== null)
      .sort((a, b) => (b.gap_k1_k4 ?? 0) - (a.gap_k1_k4 ?? 0))
      .slice(0, 10)
    return {
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: 160, right: 24, top: 16, bottom: 32 },
      xAxis: { type: 'value', name: 'Poin persen' },
      yAxis: { type: 'category', data: top.map((row) => row.region_name) },
      series: [
        {
          type: 'bar',
          data: top.map((row) => row.gap_k1_k4 ?? 0),
          itemStyle: { color: '#b45309' },
        },
      ],
    }
  }, [cascade])

  const feByRegion = useMemo(() => {
    const grouped = new Map<number, { name: string; FE1?: number; FE3?: number }>()
    for (const row of fe) {
      const current = grouped.get(row.region_code) ?? { name: row.region_name }
      if (row.tablet_type === 'FE1') current.FE1 = row.coverage
      if (row.tablet_type === 'FE3') current.FE3 = row.coverage
      grouped.set(row.region_code, current)
    }
    return [...grouped.values()].filter((row) => row.FE1 !== undefined && row.FE3 !== undefined)
  }, [fe])

  if (burdenQuery.isLoading || cascadeQuery.isLoading || feQuery.isLoading) {
    return <LoadingState />
  }
  if (burdenQuery.isError || cascadeQuery.isError || feQuery.isError) {
    return (
      <ErrorState
        message={
          (burdenQuery.error ?? cascadeQuery.error ?? feQuery.error)?.message ??
          'Kesalahan tidak diketahui'
        }
      />
    )
  }

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Beban & layanan</p>
        <h1 className="mt-1 text-2xl font-bold">Tingkat tinggi tidak selalu berarti beban terbesar</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Kota Tasikmalaya memiliki tingkat tertinggi 2024 (17,08%), sedangkan Kabupaten
          Bandung dan Garut menyumbang jumlah kasus terbesar. Cascade ANC dan tablet Fe
          menunjukkan celah layanan yang berbeda.
        </p>
      </header>

      <InsightChart
        title="Tingkat stunting tertinggi 2024"
        subtitle="Sepuluh kabupaten/kota dengan persentase tertinggi; jumlah kasus ada di tabel."
        note="Persen dan jumlah menjawab pertanyaan prioritas yang berbeda; jangan hanya memakai satu ukuran."
        option={burdenOption}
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
            {[...burden]
              .sort((a, b) => b.pct - a.pct)
              .slice(0, 10)
              .map((row) => (
                <tr key={row.region_code} className="border-t border-slate-100">
                  <td className="p-2">{row.region_name}</td>
                  <td className="p-2">{formatNumber(row.pct)}%</td>
                  <td className="p-2">{row.stunting_count.toLocaleString('id-ID')}</td>
                </tr>
              ))}
          </tbody>
        </table>
      </InsightChart>

      <InsightChart
        title="Celah K1→K4 terbesar di Kota Cirebon dan Pangandaran (2024)"
        subtitle="Sepuluh wilayah dengan gap K1−K4 terbesar; median provinsi 0,74 pp."
        note="Jendela cascade lengkap hanya 2022–2024; nilai >100% merupakan estimasi sasaran."
        option={cascadeOption}
      >
        <table className="min-w-full text-left text-xs">
          <thead>
            <tr>
              <th className="p-2">Wilayah</th>
              <th className="p-2">K1</th>
              <th className="p-2">K4</th>
              <th className="p-2">K6</th>
              <th className="p-2">K1−K4</th>
            </tr>
          </thead>
          <tbody>
            {[...cascade]
              .filter((row) => row.gap_k1_k4 !== null)
              .sort((a, b) => (b.gap_k1_k4 ?? 0) - (a.gap_k1_k4 ?? 0))
              .slice(0, 10)
              .map((row) => (
                <tr key={row.region_code} className="border-t border-slate-100">
                  <td className="p-2">{row.region_name}</td>
                  <td className="p-2">{formatNumber(row.K1)}%</td>
                  <td className="p-2">{formatNumber(row.K4)}%</td>
                  <td className="p-2">{formatNumber(row.K6)}%</td>
                  <td className="p-2">{formatNumber(row.gap_k1_k4)} pp</td>
                </tr>
              ))}
          </tbody>
        </table>
      </InsightChart>

      <section className="rounded-xl border border-slate-200 bg-white p-4">
        <h2 className="font-semibold">Tablet Fe1 vs Fe3 (2018)</h2>
        <p className="mt-1 text-xs text-slate-500">
          Median FE1 100,67% vs FE3 94,91%; gap 7,48 pp dan tidak ada wilayah dengan FE3 &gt; FE1.
          Nilai &gt;100% berasal dari penyebut estimasi.
        </p>
        <div className="mt-3 max-h-80 overflow-auto">
          <table className="min-w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-slate-600">
                <th className="p-2">Wilayah</th>
                <th className="p-2">FE1</th>
                <th className="p-2">FE3</th>
                <th className="p-2">Gap</th>
              </tr>
            </thead>
            <tbody>
              {feByRegion
                .map((row) => ({ ...row, gap: (row.FE1 ?? 0) - (row.FE3 ?? 0) }))
                .sort((a, b) => b.gap - a.gap)
                .slice(0, 12)
                .map((row, index) => (
                  <tr key={`${row.name}-${index}`} className="border-b border-slate-100">
                    <td className="p-2">{row.name}</td>
                    <td className="p-2">{formatNumber(row.FE1)}%</td>
                    <td className="p-2">{formatNumber(row.FE3)}%</td>
                    <td className="p-2">{formatNumber(row.gap)} pp</td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}
