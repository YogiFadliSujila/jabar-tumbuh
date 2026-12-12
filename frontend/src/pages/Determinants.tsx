import { useQuery } from '@tanstack/react-query'
import { apiGet, type Insight } from '../api/client'
import { ErrorState, LoadingState } from '../components/State'

const IDS = ['INS-006', 'INS-007', 'INS-008', 'INS-009', 'INS-011']

export default function Determinants() {
  const query = useQuery({
    queryKey: ['insights', 'determinants'],
    queryFn: () => apiGet<Insight[]>('/api/v1/insights', { status: 'validated' }),
  })

  if (query.isLoading) return <LoadingState />
  if (query.isError) return <ErrorState message={query.error.message} />

  const rows = (query.data?.data ?? []).filter((insight) => IDS.includes(insight.id))

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Determinan & kapasitas</p>
        <h1 className="mt-1 text-2xl font-bold">Asosiasi yang tahan uji, dan yang tidak</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Halaman ini merangkum uji ketahanan: korelasi pooled, within-region, dan two-way
          (wilayah+tahun). Temuan null tetap ditampilkan agar tidak diulang tanpa bukti baru.
        </p>
      </header>

      <div className="grid gap-4 md:grid-cols-2">
        {rows.map((insight) => (
          <article key={insight.id} className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-semibold text-teal-700">
              {insight.id} · {insight.chart_id ?? '—'} · {insight.confidence}
            </p>
            <h2 className="mt-1 font-semibold">{insight.title}</h2>
            <p className="mt-2 text-sm text-slate-600">{insight.statement}</p>
            <p className="mt-3 text-xs text-slate-500">{insight.method}</p>
            <details className="mt-2 text-xs text-slate-500">
              <summary className="cursor-pointer">Bukti (JSON)</summary>
              <pre className="mt-2 overflow-x-auto rounded bg-slate-50 p-2">
                {JSON.stringify(insight.evidence, null, 2)}
              </pre>
            </details>
          </article>
        ))}
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-4 text-sm text-slate-600">
        <h2 className="font-semibold text-slate-900">Keputusan chart</h2>
        <p className="mt-2">
          C10 (sanitasi), C11 (ASI/IMD/BBLR), C13 (ranking determinan), C17 (layanan ibu),
          C19 (kapasitas) ditolak untuk iterasi ini karena tidak ada asosiasi independen
          yang tahan uji. Lihat `docs/06-CHART-CATALOG.md` untuk alasan lengkap.
        </p>
      </section>
    </div>
  )
}
