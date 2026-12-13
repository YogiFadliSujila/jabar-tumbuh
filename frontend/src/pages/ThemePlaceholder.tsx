import { Link } from 'react-router-dom'
import FilterBar from '../components/FilterBar'
import NullFindingsBox from '../components/NullFindingsBox'
import { useUrlFilters } from '../hooks/useUrlFilters'

type Props = {
  title: string
  kicker: string
  description: string
  chartIds: string[]
  nullInsights: string[]
  legacyLinks: Array<{ to: string; label: string }>
  note?: string
}

export default function ThemePlaceholder({
  title,
  kicker,
  description,
  chartIds,
  nullInsights,
  legacyLinks,
  note,
}: Props) {
  const { tahun, wilayah } = useUrlFilters()

  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">{kicker}</p>
        <h1 className="mt-1 text-2xl font-bold sm:text-3xl">{title}</h1>
        <p className="mt-2 max-w-3xl text-slate-600">{description}</p>
      </header>

      <FilterBar />

      <section className="rounded-xl border border-slate-200 bg-white p-4 text-sm text-slate-600">
        <p>
          Fondasi halaman siap. Filter aktif:{' '}
          <strong>tahun {tahun ?? 'semua'}</strong>,{' '}
          <strong>wilayah {wilayah ?? 'semua'}</strong>.
        </p>
        <p className="mt-2">
          Chart yang akan diisi pada tahap berikutnya: {chartIds.join(', ')}.
        </p>
        {note && (
          <p className="mt-2 rounded-md border border-amber-200 bg-amber-50 px-2 py-1 text-xs text-amber-900">
            {note}
          </p>
        )}
        <p className="mt-2 text-xs text-slate-500">
          Halaman lama tetap tersedia sampai pengganti selesai:{' '}
          {legacyLinks.map((link, index) => (
            <span key={link.to}>
              {index > 0 && ' · '}
              <Link className="text-teal-800 underline" to={link.to}>
                {link.label}
              </Link>
            </span>
          ))}
        </p>
      </section>

      <NullFindingsBox insights={nullInsights} />
    </div>
  )
}
