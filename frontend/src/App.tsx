import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import Determinants from './pages/Determinants'
import Explorer from './pages/Explorer'
import Inequality from './pages/Inequality'
import Methodology from './pages/Methodology'
import MapTrend from './pages/MapTrend'
import Overview from './pages/Overview'
import Quality from './pages/Quality'
import Services from './pages/Services'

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
      </BrowserRouter>
    </QueryClientProvider>
  )
}
