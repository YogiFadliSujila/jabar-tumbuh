import { NavLink, Outlet } from 'react-router-dom'
import { THEME_ROUTES_ENABLED } from '../config/features'

const themeLinks = [
  { to: '/', label: 'Dashboard' },
  { to: '/status-gizi', label: 'Status Gizi' },
  { to: '/ibu-hamil-persalinan', label: 'Ibu Hamil' },
  { to: '/bayi-asi', label: 'Bayi & ASI' },
  { to: '/sanitasi-infeksi', label: 'Sanitasi' },
  { to: '/layanan-pemantauan', label: 'Layanan' },
  { to: '/metodologi', label: 'Metodologi' },
]

const legacyLinks = [
  { to: '/', label: 'Ringkasan' },
  { to: '/peta', label: 'Peta & Tren' },
  { to: '/ketimpangan', label: 'Ketimpangan' },
  { to: '/layanan', label: 'Beban & Layanan' },
  { to: '/determinan', label: 'Determinan & Kapasitas' },
  { to: '/eksplorer', label: 'Data Explorer' },
  { to: '/kualitas', label: 'Kualitas Data' },
  { to: '/metodologi', label: 'Metodologi' },
]

const links = THEME_ROUTES_ENABLED ? themeLinks : legacyLinks
const footerLinks = THEME_ROUTES_ENABLED
  ? legacyLinks.filter((link) => link.to !== '/' && link.to !== '/metodologi')
  : []

export default function Layout() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-col gap-3 px-4 py-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-widest text-teal-700">
              Jawa Barat · Data terbuka
            </p>
            <h1 className="text-xl font-bold">Dashboard Stunting & Gizi</h1>
          </div>
          <nav aria-label="Navigasi utama" className="flex flex-wrap gap-1">
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                className={({ isActive }) =>
                  `rounded-md px-3 py-2 text-sm font-medium ${
                    isActive
                      ? 'bg-teal-700 text-white'
                      : 'text-slate-600 hover:bg-slate-100'
                  }`
                }
              >
                {link.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8">
        <Outlet />
      </main>
      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto max-w-6xl px-4 py-6 text-xs text-slate-500">
          <p>
            Sumber: Galura Jabar (Pemerintah Provinsi Jawa Barat). Sinkronisasi
            terakhir: 12 Desember 2026.
          </p>
          <p className="mt-1">
            Data administratif tingkat kabupaten/kota — bukan prevalensi survei
            dan bukan kesimpulan tingkat individu. Nilai ber-flag ditampilkan
            dengan penanda.
          </p>
          {footerLinks.length > 0 && (
            <nav aria-label="Halaman lama" className="mt-3 flex flex-wrap gap-x-3 gap-y-1">
              {footerLinks.map((link) => (
                <NavLink key={link.to} className="underline hover:text-slate-800" to={link.to}>
                  {link.label}
                </NavLink>
              ))}
            </nav>
          )}
        </div>
      </footer>
    </div>
  )
}
