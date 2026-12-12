import { useQuery } from '@tanstack/react-query'
import { apiGet, formatNumber, type Consistency, type QualityRow } from '../api/client'
import { ErrorState, LoadingState } from '../components/State'

export default function Quality() {
  const qualityQuery = useQuery({
    queryKey: ['data-quality'],
    queryFn: () => apiGet<QualityRow[]>('/api/v1/data-quality'),
  })
  const consistencyQuery = useQuery({
    queryKey: ['consistency-stunting'],
    queryFn: () => apiGet<Consistency>('/api/v1/analytics/consistency/stunting'),
  })

  if (qualityQuery.isLoading || consistencyQuery.isLoading) return <LoadingState />
  if (qualityQuery.isError || consistencyQuery.isError) {
    return (
      <ErrorState
        message={
          (qualityQuery.error ?? consistencyQuery.error)?.message ?? 'Kesalahan tidak diketahui'
        }
      />
    )
  }

  const quality = qualityQuery.data?.data ?? []
  const consistency = consistencyQuery.data?.data
  const byDataset = quality.reduce<Record<string, QualityRow[]>>((acc, row) => {
    acc[row.dataset_key] = [...(acc[row.dataset_key] ?? []), row]
    return acc
  }, {})

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Kualitas data</p>
        <h1 className="mt-1 text-2xl font-bold">Apa yang perlu dibaca dengan hati-hati</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Nol pada data persen berarti tidak tersedia; persentase di atas 100%
          mencerminkan penyebut estimasi; dua penyebut balita ditimbang 2021 tidak
          masuk akal dan diberi flag. Nilai tidak dihapus.
        </p>
      </header>

      {consistency && (
        <section className="rounded-xl border border-slate-200 bg-white p-4">
          <h2 className="font-semibold">Konsistensi stunting resmi vs hitung-ulang</h2>
          <div className="mt-3 grid gap-3 sm:grid-cols-4">
            <Metric label="Pasangan dipakai" value={`${consistency.n} / ${consistency.total_pairs}`} />
            <Metric label="MAE" value={`${formatNumber(consistency.mae_pp)} pp`} />
            <Metric label="P90 |selisih|" value={`${formatNumber(consistency.p90_abs_diff_pp)} pp`} />
            <Metric label="Dalam ±2 pp" value={String(consistency.within_2pp)} />
          </div>
          <p className="mt-3 text-xs text-slate-500">
            Selisih besar bukan alasan mengganti angka resmi; hitung-ulang hanya alat
            uji kualitas. Dua penyebut 2021 (Kuningan 62, Cirebon 142) dikecualikan dari
            statistik utama; baris tersebut tetap ditampilkan di audit.
          </p>
        </section>
      )}

      <section className="rounded-xl border border-slate-200 bg-white p-4">
        <h2 className="mb-3 font-semibold">Ringkasan flag per dataset</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-slate-600">
                <th className="p-2">Dataset</th>
                <th className="p-2">Flag</th>
                <th className="p-2">Baris</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(byDataset).map(([dataset, rows]) =>
                (rows ?? []).map((row) => (
                  <tr key={`${dataset}-${row.flag}`} className="border-b border-slate-100">
                    <td className="p-2 font-mono text-xs">{dataset}</td>
                    <td className="p-2">{row.flag}</td>
                    <td className="p-2">{row.rows}</td>
                  </tr>
                )),
              )}
            </tbody>
          </table>
        </div>
      </section>

      {consistency && consistency.deviations.length > 0 && (
        <section className="rounded-xl border border-slate-200 bg-white p-4">
          <h2 className="mb-1 font-semibold">Wilayah-tahun dengan |selisih| &gt; 2 pp</h2>
          <p className="mb-3 text-xs text-slate-500">
            {consistency.deviations.length} pasangan; daftar lengkap untuk review.
          </p>
          <div className="max-h-80 overflow-auto">
            <table className="min-w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-slate-600">
                  <th className="p-2">Wilayah</th>
                  <th className="p-2">Tahun</th>
                  <th className="p-2">Resmi</th>
                  <th className="p-2">Hitung ulang</th>
                  <th className="p-2">Selisih</th>
                </tr>
              </thead>
              <tbody>
                {consistency.deviations.map((row) => (
                  <tr key={`${row.region_code}-${row.year}`} className="border-b border-slate-100">
                    <td className="p-2">{row.region_name}</td>
                    <td className="p-2">{row.year}</td>
                    <td className="p-2">{formatNumber(row.reported_pct)}%</td>
                    <td className="p-2">{formatNumber(row.computed_pct)}%</td>
                    <td className="p-2">{formatNumber(row.diff_pp)} pp</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  )
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg bg-slate-50 p-3">
      <p className="text-xs text-slate-500">{label}</p>
      <p className="text-lg font-semibold">{value}</p>
    </div>
  )
}
