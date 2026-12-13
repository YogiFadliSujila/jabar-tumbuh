type Props = {
  years?: number[] | number | null
  className?: string
}

export default function SeriesBreakBadge({ years, className = '' }: Props) {
  const list =
    years === null || years === undefined
      ? []
      : Array.isArray(years)
        ? years
        : [years]
  if (list.length === 0) return <span className="text-slate-400">—</span>
  return (
    <span
      className={`inline-flex rounded-full border border-amber-300 bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-900 ${className}`}
      title="Perubahan tajam pada angka saat penyebut penimbangan stabil; nilai tetap ditampilkan tetapi tidak dipakai untuk klaim terbaik/terburuk."
    >
      Patahan {list.join(', ')}
    </span>
  )
}
