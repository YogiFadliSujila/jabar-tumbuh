import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { lazy, Suspense } from 'react'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { LoadingState } from './components/State'

const Overview = lazy(() => import('./pages/Overview'))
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
