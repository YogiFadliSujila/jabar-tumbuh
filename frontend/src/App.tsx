import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { lazy, Suspense } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { LoadingState } from './components/State'
import { THEME_ROUTES_ENABLED } from './config/features'
import ThemePlaceholder from './pages/ThemePlaceholder'

const Overview = lazy(() => import('./pages/Overview'))
const StatusGizi = lazy(() => import('./pages/StatusGizi'))
const MapTrend = lazy(() => import('./pages/MapTrend'))
const Inequality = lazy(() => import('./pages/Inequality'))
const Services = lazy(() => import('./pages/Services'))
const Determinants = lazy(() => import('./pages/Determinants'))
const Explorer = lazy(() => import('./pages/Explorer'))
const Quality = lazy(() => import('./pages/Quality'))
const Methodology = lazy(() => import('./pages/Methodology'))

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
})

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Suspense fallback={<LoadingState />}>
          <Routes>
            <Route element={<Layout />}>
              <Route index element={<Overview />} />
              <Route path="/ketimpangan" element={<Inequality />} />
              <Route path="/peta" element={<MapTrend />} />
              <Route path="/layanan" element={<Services />} />
              <Route path="/determinan" element={<Determinants />} />
              {THEME_ROUTES_ENABLED && (
                <>
              <Route path="/status-gizi" element={<StatusGizi />} />
              <Route
                path="/ibu-hamil-persalinan"
                element={
                  <ThemePlaceholder
                    kicker="Ibu Hamil dan Persalinan"
                    title="Layanan dan risiko maternal"
                    description="Cascade ANC, persalinan fasyankes, tablet Fe, dan beban ibu hamil."
                    chartIds={['M1', 'M2', 'M3', 'M4', 'M7']}
                    nullInsights={['INS-009', 'INS-007']}
                    legacyLinks={[{ to: '/layanan', label: 'Beban & Layanan lama' }]}
                  />
                }
              />
              <Route
                path="/bayi-asi"
                element={
                  <ThemePlaceholder
                    kicker="Bayi dan Pemberian ASI"
                    title="Praktik bayi dan beban BBLR"
                    description="ASI eksklusif, IMD, BBLR persen dan absolut, serta denominator kelahiran."
                    chartIds={['B1', 'B2', 'B3', 'B4', 'B6', 'B7', 'B8']}
                    nullInsights={['INS-007', 'INS-014', 'INS-028']}
                    legacyLinks={[{ to: '/layanan', label: 'Beban & Layanan lama' }]}
                  />
                }
              />
              <Route
                path="/sanitasi-infeksi"
                element={
                  <ThemePlaceholder
                    kicker="Sanitasi dan Infeksi"
                    title="Lingkungan dan diare"
                    description="Sanitasi layak, diare per 1.000 balita ditimbang, dan prioritas WASH deskriptif."
                    chartIds={['S1', 'S2', 'S5', 'S6', 'S9']}
                    nullInsights={['INS-008', 'INS-027']}
                    legacyLinks={[{ to: '/determinan', label: 'Determinan lama' }]}
                  />
                }
              />
              <Route
                path="/layanan-pemantauan"
                element={
                  <ThemePlaceholder
                    kicker="Layanan dan Pemantauan"
                    title="Kapasitas dan penimbangan"
                    description="Kapasitas tenaga/fasilitas, jumlah balita ditimbang, dan kualitas data posyandu."
                    chartIds={['L1', 'L3', 'L4', 'L5', 'L7']}
                    nullInsights={['INS-011', 'INS-028']}
                    note="Catatan L3: Kab. Bogor 6.231 (2023) adalah angka sesudah patahan 2022→2023; jangan dibaca sebagai penurunan nyata. Chart L3 wajib memakai flag series_break saat dibangun."
                    legacyLinks={[
                      { to: '/layanan', label: 'Beban & Layanan lama' },
                      { to: '/determinan', label: 'Determinan lama' },
                    ]}
                  />
                }
              />
                </>
              )}
              {!THEME_ROUTES_ENABLED && (
                <>
                  <Route path="/status-gizi" element={<Navigate to="/peta" replace />} />
                  <Route
                    path="/ibu-hamil-persalinan"
                    element={<Navigate to="/layanan" replace />}
                  />
                  <Route path="/bayi-asi" element={<Navigate to="/layanan" replace />} />
                  <Route
                    path="/sanitasi-infeksi"
                    element={<Navigate to="/determinan" replace />}
                  />
                  <Route
                    path="/layanan-pemantauan"
                    element={<Navigate to="/layanan" replace />}
                  />
                </>
              )}
              <Route path="/eksplorer" element={<Explorer />} />
              <Route path="/kualitas" element={<Quality />} />
              <Route path="/metodologi" element={<Methodology />} />
            </Route>
          </Routes>
        </Suspense>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
