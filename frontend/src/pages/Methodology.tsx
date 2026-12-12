export default function Methodology() {
  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Metodologi & kualitas data</p>
        <h1 className="mt-1 text-2xl font-bold">Cara membaca dashboard ini</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Dashboard memakai 22 dataset Galura Jabar (Dinas Kesehatan) yang disinkronkan
          ke database pada 12 Desember 2026. Stunting memakai angka resmi
          `persentase_balita_stunting`; angka hitung-ulang hanya dipakai untuk uji
          kualitas.
        </p>
      </header>

      <section className="prose max-w-none rounded-xl border border-slate-200 bg-white p-5 text-sm text-slate-700">
        <h2 className="text-lg font-semibold text-slate-900">Batasan utama</h2>
        <ul className="mt-2 list-disc space-y-2 pl-5">
          <li>Data tingkat kabupaten/kota, bukan data individu. Korelasi bersifat ekologis.</li>
          <li>Data administratif (laporan rutin), bukan survei prevalensi; lonjakan 2020 perlu kehati-hatian.</li>
          <li>Nol pada data persen berarti tidak tersedia, bukan nol kasus.</li>
          <li>Persentase &gt;100% mencerminkan estimasi sasaran; nilai tidak dipotong.</li>
          <li>Dua penyebut balita ditimbang 2021 (Kuningan 62, Cirebon 142) diberi flag dan tidak dipakai untuk analitik default.</li>
          <li>Unduh CSV ditahan sampai ketentuan penggunaan Galura diperiksa manusia.</li>
        </ul>

        <h2 className="mt-5 text-lg font-semibold text-slate-900">Metode</h2>
        <ul className="mt-2 list-disc space-y-2 pl-5">
          <li>Tren: median + Q1/Q3; rata-rata berbobot balita ditimbang.</li>
          <li>Ketimpangan: CV, Gini, P90/P10 per tahun.</li>
          <li>Uji hubungan: Spearman pooled, within-region, dan two-way (wilayah+tahun).</li>
          <li>Uji kualitas: MAE, P90 |selisih|, daftar deviasi &gt;2 pp; audit penyebut.</li>
        </ul>

        <h2 className="mt-5 text-lg font-semibold text-slate-900">Chart final</h2>
        <p className="mt-2">
          Approved: C01 tren, C02 peta 2024, C03 perubahan wilayah, C04 ketimpangan,
          C06 kualitas, C07 konsistensi, C08 beban vs tingkat, C15 cascade ANC
          2022–2024, C16 tablet Fe 2013–2018, C20 guncangan 2020, C22 ringkasan.
          Chart lain ditolak dengan alasan di `docs/06-CHART-CATALOG.md`.
        </p>

        <h2 className="mt-5 text-lg font-semibold text-slate-900">Sumber</h2>
        <p className="mt-2">
          Galura Data Jabar, Pemerintah Provinsi Jawa Barat. Atribusi wajib. Data
          disediakan sebagai data terbuka; penggunaan non-komersial sesuai ketentuan
          portal.
        </p>
      </section>
    </div>
  )
}
