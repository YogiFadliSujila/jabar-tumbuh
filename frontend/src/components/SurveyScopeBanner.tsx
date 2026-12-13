import { SURVEY_SOURCE, SURVEY_STUNTING } from '../config/survey'

type Props = {
  compact?: boolean
}

export default function SurveyScopeBanner({ compact = false }: Props) {
  return (
    <aside
      className={`rounded-xl border border-amber-300 bg-amber-50 text-amber-950 ${
        compact ? 'p-4' : 'p-4 sm:p-5'
      }`}
      role="note"
      aria-label="Bukan prevalensi survei"
    >
      <p className="text-sm font-semibold">Bukan prevalensi survei (SSGI/SKI)</p>
      <p className="mt-1 text-sm leading-relaxed">
        Angka di halaman ini adalah hasil <strong>pelaporan layanan</strong> (penimbangan
        dan pengukuran di posyandu/fasilitas kesehatan), bukan estimasi prevalensi
        populasi. Jangan memakai angka ini untuk menilai target stunting nasional.
      </p>
      <div className="mt-3 grid gap-2 text-xs sm:grid-cols-3">
        {SURVEY_STUNTING.map((point) => (
          <div key={point.year} className="rounded-lg bg-white/70 px-3 py-2">
            <span className="font-semibold">{point.source}</span>
            <span className="ml-1 text-amber-900">{point.value.toLocaleString('id-ID')}%</span>
          </div>
        ))}
      </div>
      <p className="mt-2 text-xs leading-relaxed text-amber-900">
        Pembanding provinsi di atas berasal dari {SURVEY_SOURCE}. Perbedaan level dan arah
        dapat terjadi karena metode, cakupan, dan definisi. Survei tidak digambar pada sumbu
        yang sama dengan data layanan; Status Gizi menyediakan toggle pembanding pada sumbu
        kanan.
      </p>
    </aside>
  )
}
