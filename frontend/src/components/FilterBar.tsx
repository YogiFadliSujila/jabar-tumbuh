import { useQuery } from '@tanstack/react-query'
import { apiGet } from '../api/client'
import { useUrlFilters } from '../hooks/useUrlFilters'

type Region = {
  code: number
  name: string
  type: string
}

const YEARS = Array.from({ length: 12 }, (_, index) => 2014 + index)

export default function FilterBar() {
  const { tahun, wilayah, setTahun, setWilayah, clear } = useUrlFilters()
  const regions = useQuery({
    queryKey: ['meta', 'regions'],
    queryFn: () => apiGet<Region[]>('/api/v1/meta/regions'),
    staleTime: 60 * 60 * 1000,
  })

  return (
    <section
      aria-label="Filter global"
      className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:flex-row sm:items-end sm:justify-between"
    >
      <div className="flex flex-wrap items-end gap-3">
        <label className="text-sm">
          <span className="mb-1 block font-medium text-slate-700">Tahun</span>
          <select
            className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            value={tahun ?? ''}
            onChange={(event) =>
              setTahun(event.target.value ? Number(event.target.value) : undefined)
            }
          >
            <option value="">Semua tahun</option>
            {YEARS.map((year) => (
              <option key={year} value={year}>
                {year}
              </option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          <span className="mb-1 block font-medium text-slate-700">Wilayah</span>
          <select
            className="min-w-56 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            value={wilayah ?? ''}
            onChange={(event) =>
              setWilayah(event.target.value ? Number(event.target.value) : undefined)
            }
          >
            <option value="">Semua wilayah</option>
            {(regions.data?.data ?? []).map((region) => (
              <option key={region.code} value={region.code}>
                {region.name}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="flex items-center gap-3">
        <p className="text-xs text-slate-500">
          Filter tersimpan di URL: <code>?tahun=&wilayah=</code>
        </p>
        {(tahun || wilayah) && (
          <button
            type="button"
            onClick={clear}
            className="rounded-md border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Hapus filter
          </button>
        )}
      </div>
    </section>
  )
}
