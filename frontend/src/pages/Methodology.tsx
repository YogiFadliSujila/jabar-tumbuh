export default function Methodology() {
  return (
    <div className="space-y-6">
      <header>
        <p className="text-sm font-semibold text-teal-700">Metodologi & kualitas data</p>
        <h1 className="mt-1 text-2xl font-bold">Cara membaca dashboard ini</h1>
        <p className="mt-2 max-w-3xl text-slate-600">
          Dashboard memakai 22 dataset Galura Jabar (Dinas Kesehatan) yang disinkronkan
          ke database pada 12 Desember 2026. Stunting memakai angka resmi
          <code className="mx-1 rounded bg-slate-100 px-1">persentase_balita_stunting</code>;
          angka hitung-ulang hanya dipakai untuk uji kualitas.
        </p>
      </header>

      <section className="prose max-w-none rounded-xl border border-slate-200 bg-white p-5 text-sm text-slate-700">
        <h2 className="text-lg font-semibold text-slate-900">Data layanan, bukan survei</h2>
        <p className="mt-2">
          Angka stunting di dashboard berasal dari pelaporan layanan (penimbangan dan
          pengukuran di posyandu/fasilitas kesehatan), bukan estimasi prevalensi populasi.
          Pembanding survei Provinsi Jawa Barat: <strong>SSGI 2021 24,5%</strong>,{' '}
          <strong>SSGI 2022 20,2%</strong>, dan <strong>SKI 2023 21,7%</strong>. Sumber:
          Kemenkes RI. Perbedaan level dan arah dapat terjadi karena metode, cakupan, dan
          definisi. Jangan memakai angka layanan untuk menilai target stunting nasional.
        </p>

        <h2 className="mt-5 text-lg font-semibold text-slate-900">Batasan utama</h2>
        <ul className="mt-2 list-disc space-y-2 pl-5">
          <li>Data tingkat kabupaten/kota, bukan data individu. Korelasi bersifat ekologis.</li>
          <li>Data administratif (laporan rutin), bukan survei prevalensi; lonjakan 2020 perlu kehati-hatian.</li>
          <li>Nol pada data persen berarti tidak tersedia, bukan nol kasus.</li>
          <li>Persentase &gt;100% mencerminkan estimasi sasaran; nilai tidak dipotong.</li>
          <li>Dua penyebut balita ditimbang 2021 (Kuningan 62, Cirebon 142) diberi flag dan tidak dipakai untuk analitik default.</li>
          <li>2024 diduga undercount: penimbangan turun 6,8% vs 2023, dan bayi lahir 2024 belum tersedia.</li>
          <li>Unduh CSV ditahan sampai ketentuan penggunaan Galura diperiksa manusia.</li>
        </ul>

        <h2 className="mt-5 text-lg font-semibold text-slate-900">Patahan deret (series_break)</h2>
        <p className="mt-2">
          Patahan deret adalah perubahan angka stunting <strong>≥50%</strong> dalam satu
          tahun ketika jumlah balita ditimbang bergerak <strong>≤10%</strong>. Flag ini
          bersifat diagnostik: nilai tetap ditampilkan, tetapi wilayah ber-patahan tidak
          dipakai untuk judul “terbaik/terburuk”. Penanda berlaku pada tahun patahan dan
          satu tahun sesudahnya; untuk perubahan 2019→2024, setiap patahan dalam periode
          ikut ditandai. Contoh: Kab. Bogor 2023 turun 4,78%→1,59% saat penimbangan naik
          4,7%; angka 2024 (1,91%) adalah level setelah patahan.
        </p>

        <h2 className="mt-5 text-lg font-semibold text-slate-900">Metode</h2>
        <ul className="mt-2 list-disc space-y-2 pl-5">
          <li>Tren: median + Q1/Q3; rata-rata berbobot memakai <strong>bobot tetap 2019</strong> agar perubahan cakupan tidak mengubah komposisi wilayah.</li>
          <li>Ketimpangan: CV, Gini, P90/P10 per tahun.</li>
          <li>Uji hubungan: Spearman pooled, within-region, dan two-way (wilayah+tahun).</li>
          <li>Uji kualitas: MAE, P90 |selisih|, daftar deviasi &gt;2 pp; audit penyebut.</li>
          <li>G8 adalah konteks: regresi OLS dan residual untuk mencari wilayah yang menyimpang dari pola underweight–stunting, bukan klaim determinan.</li>
        </ul>

        <h2 className="mt-5 text-lg font-semibold text-slate-900">Anomali berlawanan arah: Kab. Karawang</h2>
        <p className="mt-2">
          Dari 2019 ke 2024, total balita ditimbang provinsi turun dari 3.175.075 menjadi
          2.636.149 (-17,0%). Satu wilayah bergerak berlawanan: <strong>Kab. Karawang
          +47.156 (+42,9%)</strong>. Ini kemungkinan perluasan cakupan penimbangan, bukan
          penurunan prevalensi. Karena itu total provinsi tidak sama dengan jumlah penurunan
          semua wilayah yang turun. Tren berbobot memakai bobot tetap 2019 untuk melindungi
          perbandingan dari perubahan cakupan ini.
        </p>

        <h2 className="mt-5 text-lg font-semibold text-slate-900">Chart final</h2>
        <p className="mt-2">
          Approved: C01 tren, C02 peta 2024, C03 perubahan wilayah, C04 ketimpangan,
          C06 kualitas, C07 konsistensi, C08 beban vs tingkat, C15 cascade ANC
          2022–2024, C16 tablet Fe 2013–2018, C20 guncangan 2020, C22 ringkasan.
          Chart lain ditolak dengan alasan di <code className="rounded bg-slate-100 px-1">docs/06-CHART-CATALOG.md</code>.
        </p>

        <h2 className="mt-5 text-lg font-semibold text-slate-900">Sumber</h2>
        <p className="mt-2">
          Data layanan: Galura Data Jabar, Pemerintah Provinsi Jawa Barat. Atribusi wajib.
          Data disediakan sebagai data terbuka; penggunaan non-komersial sesuai ketentuan
          portal. Pembanding survei: Kemenkes RI, SSGI 2021–2022 dan SKI 2023. Angka survei
          dikutip sebagai konteks, bukan untuk menggantikan data layanan.
        </p>
      </section>
    </div>
  )
}
