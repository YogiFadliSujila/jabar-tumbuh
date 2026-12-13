type NullFinding = {
  label: string
  n: string
  period: string
  limitation: string
  insight: string
}

const ALL: NullFinding[] = [
  {
    label: 'BBLR ↔ stunting',
    n: '154 pasangan; 27 wilayah',
    period: '2019–2024',
    limitation: 'Tidak terdeteksi setelah kontrol wilayah+tahun; data ekologis.',
    insight: 'INS-007',
  },
  {
    label: 'Sanitasi ↔ stunting',
    n: '293 pasangan; 27 wilayah',
    period: '2019–2024',
    limitation: 'Tidak terdeteksi setelah kontrol tahun; definisi sanitasi administratif.',
    insight: 'INS-008',
  },
  {
    label: 'ANC K4 / persalinan ↔ stunting',
    n: '162 / 108 pasangan',
    period: '2019–2024',
    limitation: 'Tidak terdeteksi; cakupan layanan bukan kualitas layanan.',
    insight: 'INS-009',
  },
  {
    label: 'Kapasitas puskesmas ↔ stunting',
    n: '158 pasangan; 27 wilayah',
    period: '2019–2024',
    limitation: 'Tidak terdeteksi; rasio kapasitas memakai penyebut cakupan.',
    insight: 'INS-011',
  },
  {
    label: 'ASI eksklusif ↔ stunting',
    n: '188 pasangan',
    period: '2019–2024',
    limitation: 'Efek lemah; denominator ASI tidak tersedia; belum bootstrap.',
    insight: 'INS-014',
  },
  {
    label: 'Posyandu aktif / nakes gizi ↔ stunting',
    n: '160 / 157 pasangan',
    period: '2019–2024',
    limitation: 'Tidak terdeteksi; % posyandu aktif tidak reliabel.',
    insight: 'INS-028',
  },
]

export default function NullFindingsBox({ insights }: { insights?: string[] }) {
  const items = insights ? ALL.filter((item) => insights.includes(item.insight)) : ALL

  return (
    <section className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950">
      <h2 className="font-semibold">Hubungan diuji, tidak terdeteksi</h2>
      <p className="mt-1 text-xs text-amber-800">
        Ini bukan klaim “tidak ada hubungan”; hasil yang tidak robust tidak
        dinaikkan menjadi insight tervalidasi.
      </p>
      <ul className="mt-3 space-y-2">
        {items.map((item) => (
          <li key={item.insight} className="rounded-lg bg-white/70 p-3">
            <p className="font-medium">
              {item.label} <span className="font-normal text-amber-700">({item.insight})</span>
            </p>
            <p className="mt-1 text-xs">
              n={item.n} · periode {item.period} · {item.limitation}
            </p>
          </li>
        ))}
      </ul>
    </section>
  )
}
