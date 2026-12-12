export function LoadingState({ label = 'Memuat data…' }: { label?: string }) {
  return (
    <div
      className="animate-pulse rounded-xl border border-slate-200 bg-white p-8 text-sm text-slate-500"
      role="status"
    >
      {label}
    </div>
  )
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div
      className="rounded-xl border border-red-200 bg-red-50 p-6 text-sm text-red-800"
      role="alert"
    >
      <p className="font-semibold">Data tidak dapat dimuat.</p>
      <p className="mt-1">{message}</p>
      <p className="mt-2 text-red-700">
        Periksa koneksi API dan coba muat ulang halaman.
      </p>
    </div>
  )
}

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-8 text-sm text-slate-500">
      {message}
    </div>
  )
}
