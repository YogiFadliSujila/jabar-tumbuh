import { useSearchParams } from 'react-router-dom'

export type UrlFilters = {
  tahun: number | undefined
  wilayah: number | undefined
  setTahun: (year: number | undefined) => void
  setWilayah: (region: number | undefined) => void
  clear: () => void
}

/** Global filters live in the URL so every theme page shares the same state. */
export function useUrlFilters(): UrlFilters {
  const [params, setParams] = useSearchParams()
  const tahunRaw = params.get('tahun')
  const wilayahRaw = params.get('wilayah')

  const update = (key: string, value: number | undefined) => {
    const next = new URLSearchParams(params)
    if (value === undefined || Number.isNaN(value)) next.delete(key)
    else next.set(key, String(value))
    setParams(next, { replace: true })
  }

  return {
    tahun: tahunRaw && !Number.isNaN(Number(tahunRaw)) ? Number(tahunRaw) : undefined,
    wilayah: wilayahRaw && !Number.isNaN(Number(wilayahRaw)) ? Number(wilayahRaw) : undefined,
    setTahun: (year) => update('tahun', year),
    setWilayah: (region) => update('wilayah', region),
    clear: () => {
      const next = new URLSearchParams(params)
      next.delete('tahun')
      next.delete('wilayah')
      setParams(next, { replace: true })
    },
  }
}
