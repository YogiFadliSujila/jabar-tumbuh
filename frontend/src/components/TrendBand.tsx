import { useMemo, useState } from 'react'
import type { EChartsOption } from 'echarts'
import { formatNumber, type TrendPoint } from '../api/client'
import type { SurveyPoint } from '../config/survey'
import InsightChart from './InsightChart'

type Props = {
  data: TrendPoint[]
  title: string
  subtitle?: string
  note?: string
  flags?: Record<string, number>
  survey?: SurveyPoint[]
  surveyNote?: string
}

export default function TrendBand({
  data,
  title,
  subtitle,
  note,
  flags,
  survey,
  surveyNote,
}: Props) {
  const [showSurvey, setShowSurvey] = useState(false)
  const option = useMemo<EChartsOption>(() => {
    const withSurvey = Boolean(survey?.length && showSurvey)
    return {
      tooltip: { trigger: 'axis' },
      legend: withSurvey
        ? { bottom: 0, data: ['Median layanan', 'Survei (SSGI/SKI)'] }
        : undefined,
      grid: { left: 48, right: withSurvey ? 52 : 16, top: 24, bottom: withSurvey ? 64 : 48 },
      xAxis: { type: 'category', data: data.map((point) => String(point.year)) },
      yAxis: withSurvey
        ? [
            {
              type: 'value',
              name: 'Layanan (%)',
              axisLabel: { formatter: '{value}%' },
            },
            {
              type: 'value',
              name: 'Survei (%)',
              min: 0,
              max: 35,
              axisLabel: { formatter: '{value}%' },
              splitLine: { show: false },
            },
          ]
        : { type: 'value', name: 'Persen', axisLabel: { formatter: '{value}%' } },
      series: [
        {
          name: 'IQR',
          type: 'custom',
          silent: true,
          z: 0,
          data: data.map((point, index) => [index, point.q1, point.q3]),
          renderItem: (_params, api) => {
            const lower = api.coord([api.value(0), api.value(1)])
            const upper = api.coord([api.value(0), api.value(2)])
            return {
              type: 'rect',
              shape: {
                x: lower[0] - 5,
                y: upper[1],
                width: 10,
                height: Math.max(0, lower[1] - upper[1]),
              },
              style: { fill: 'rgba(15, 118, 110, 0.16)' },
            }
          },
        },
        {
          name: 'Median layanan',
          type: 'line',
          data: data.map((point) => point.median),
          symbolSize: 7,
          lineStyle: { width: 3, color: '#0f766e' },
          itemStyle: { color: '#0f766e' },
          z: 2,
        },
        ...(withSurvey
          ? [
              {
                name: 'Survei (SSGI/SKI)',
                type: 'line' as const,
                yAxisIndex: 1,
                data: data.map(
                  (point) => survey?.find((item) => item.year === point.year)?.value ?? null,
                ),
                connectNulls: false,
                symbolSize: 8,
                lineStyle: { type: 'dashed' as const, color: '#b45309', width: 2 },
                itemStyle: { color: '#b45309' },
                z: 3,
              },
            ]
          : []),
      ],
    }
  }, [data, showSurvey, survey])

  const controls = survey?.length ? (
    <label className="inline-flex items-center gap-2 rounded-md border border-amber-200 bg-amber-50 px-2 py-1 text-xs text-amber-900">
      <input
        type="checkbox"
        checked={showSurvey}
        onChange={(event) => setShowSurvey(event.target.checked)}
      />
      Bandingkan dengan survei (SSGI/SKI)
    </label>
  ) : undefined

  return (
    <InsightChart
      title={title}
      subtitle={subtitle}
      note={note}
      flags={flags}
      option={option}
      controls={controls}
    >
      {showSurvey && surveyNote && (
        <p className="mb-2 rounded-md bg-amber-50 px-2 py-1 text-xs text-amber-900">
          {surveyNote}
        </p>
      )}
      <table className="min-w-full text-left text-xs">
        <thead>
          <tr>
            <th className="p-2">Tahun</th>
            <th className="p-2">n</th>
            <th className="p-2">n total</th>
            <th className="p-2">Median</th>
            <th className="p-2">Q1</th>
            <th className="p-2">Q3</th>
            {showSurvey && <th className="p-2">Survei</th>}
          </tr>
        </thead>
        <tbody>
          {data.map((row) => {
            const surveyPoint = survey?.find((item) => item.year === row.year)
            return (
              <tr key={row.year} className="border-t border-slate-100">
                <td className="p-2">{row.year}</td>
                <td className="p-2">{row.n}</td>
                <td className="p-2">{row.n_total ?? row.n}</td>
                <td className="p-2">{formatNumber(row.median)}%</td>
                <td className="p-2">{formatNumber(row.q1)}%</td>
                <td className="p-2">{formatNumber(row.q3)}%</td>
                {showSurvey && (
                  <td className="p-2">
                    {surveyPoint
                      ? `${formatNumber(surveyPoint.value)}% (${surveyPoint.source})`
                      : '—'}
                  </td>
                )}
              </tr>
            )
          })}
        </tbody>
      </table>
    </InsightChart>
  )
}
