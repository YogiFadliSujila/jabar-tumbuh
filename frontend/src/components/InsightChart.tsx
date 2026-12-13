import { useEffect, useRef, type ReactNode } from 'react'
import * as echarts from 'echarts'
import type { EChartsOption } from 'echarts'

type Props = {
  title: string
  subtitle?: string
  source?: string
  note?: string
  flags?: Record<string, number>
  option: EChartsOption
  controls?: ReactNode
  children?: ReactNode
}

export default function InsightChart({
  title,
  subtitle,
  source = 'Sumber: Galura Jabar (Pemerintah Provinsi Jawa Barat)',
  note,
  flags,
  option,
  controls,
  children,
}: Props) {
  const chartRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const element = chartRef.current
    if (!element) return
    const chart = echarts.init(element)
    chart.setOption(option)
    const observer = new ResizeObserver(() => chart.resize())
    observer.observe(element)
    return () => {
      observer.disconnect()
      chart.dispose()
    }
  }, [option])

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-6">
      <header className="mb-3">
        <h2 className="text-lg font-semibold leading-snug">{title}</h2>
        {subtitle && <p className="mt-1 text-sm text-slate-600">{subtitle}</p>}
        {flags && Object.keys(flags).length > 0 && (
          <p className="mt-2 text-xs text-amber-800">
            Flag kualitas:{' '}
            {Object.entries(flags)
              .map(([flag, count]) => `${flag} (${count})`)
              .join(', ')}
          </p>
        )}
      </header>
      {controls && <div className="mb-2">{controls}</div>}
      <div
        ref={chartRef}
        role="img"
        aria-label={title}
        className="h-72 w-full sm:h-80"
      />
      <p className="mt-2 text-xs text-slate-500">{source}</p>
      {note && <p className="mt-1 text-xs text-slate-500">{note}</p>}
      {children && (
        <details className="mt-3 text-sm">
          <summary className="cursor-pointer font-medium text-teal-800">
            Lihat tabel data
          </summary>
          <div className="mt-2 overflow-x-auto">{children}</div>
        </details>
      )}
    </section>
  )
}
