import { useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { apiGet, formatNumber, type Observation } from '../api/client'
import { EmptyState, ErrorState, LoadingState } from '../components/State'

const YEARS = [2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017, 2016, 2015, 2014]

export default function Explorer() {
  const [params, setParams] = useSearchParams()
  const year = Number(params.get('tahun') ?? '2024')
  const query = useQuery({
    queryKey: ['observations', 'stunting_pct', year],
    queryFn: () =>
      apiGet<Observation[]>('/api/v1/observations', {
        indicator: 'stunting_pct',
        year,
        per_page: 100,
      }),
  })
  const rows = query.data?.data ?? []

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Data Explorer</p>
        <h1 className="mt-1 text-2xl font-bold">Nilai mentah stunting per kabupaten/kota</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Tabel ini menampilkan nilai resmi dan flag kualitas. Angka 0 pada data persen
          berarti tidak tersedia, bukan nol kasus. Unduh CSV ditahan sampai ketentuan
          penggunaan Galura diperiksa.
        </p>
      </header>

      <label className="flex max-w-xs items-center gap-2 text-sm">
        <span className="font-medium">Tahun</span>
        <select
          className="rounded-md border border-slate-300 bg-white px-3 py-2"
          value={year}
          onChange={(event) => {
            const next = new URLSearchParams(params)
            next.set('tahun', event.target.value)
            setParams(next)
          }}
        >
          {YEARS.map((option) => (
            <option key={option} value={option}>
              {option}
            </option>
          ))}
        </select>
      </label>

      {query.isLoading && <LoadingState />}
      {query.isError && <ErrorState message={query.error.message} />}
      {query.isSuccess && rows.length === 0 && (
        <EmptyState message="Tidak ada data untuk tahun ini." />
      )}
      {query.isSuccess && rows.length > 0 && (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="min-w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-slate-600">
                <th className="p-3">Kode</th>
                <th className="p-3">Nilai</th>
                <th className="p-3">Satuan</th>
                <th className="p-3">Flag</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id} className="border-b border-slate-100">
                  <td className="p-3 font-mono text-xs">{row.region_code}</td>
                  <td className="p-3 font-semibold">
                    {formatNumber(row.value)} {row.unit === 'persen' ? '%' : ''}
                  </td>
                  <td className="p-3">{row.unit ?? '—'}</td>
                  <td className="p-3 text-xs">
                    {row.flags.length ? row.flags.join(', ') : '—'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
