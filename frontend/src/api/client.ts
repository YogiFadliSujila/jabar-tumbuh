const host = typeof window === 'undefined' ? '' : window.location.hostname
const defaultApiBase =
  host.endsWith('.vercel.app') && typeof window !== 'undefined'
    ? window.location.origin
    : 'http://localhost:8000'
const BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? defaultApiBase).replace(/\/$/, '')

export type Meta = {
  indicator: string | null
  unit: string | null
  year: number | null
  n: number | null
  flags: Record<string, number>
  source: string
  data_version: number
  computed_at: string
  cache: { hit: boolean }
  pagination: { page: number; per_page: number; total: number } | null
}

export type Envelope<T> = {
  data: T
  meta: Meta
}

export type TrendPoint = {
  year: number
  n: number
  n_total?: number
  n_excluded?: number
  median: number
  q1: number
  q3: number
  flags?: Record<string, number>
}

export type ChangeRow = {
  region_code: number
  region_name: string
  from_pct: number
  to_pct: number
  change_pp: number
  flags?: string[]
  series_break_year?: number | null
  series_break_years?: number[]
}

export type InequalityRow = {
  year: number
  n: number
  median: number
  range: number
  cv: number
  gini: number
  p90_p10: number | null
}

export type BurdenRow = {
  region_code: number
  region_name: string
  pct: number
  stunting_count: number
  flags?: string[]
  series_break_year?: number | null
}

export type Insight = {
  id: string
  title: string
  statement: string
  evidence: Record<string, unknown>
  method: string
  n_obs: number | null
  confidence: string
  chart_id: string | null
  status: string
  data_version: number | null
  computed_at: string
}

export type QualityRow = {
  dataset_key: string
  flag: string
  rows: number
}

export type Consistency = {
  n: number
  total_pairs: number
  excluded: Array<{
    region_code: number
    region_name: string
    year: number
    reported_pct: number
    computed_pct: number
    diff_pp: number
    flags: string[]
  }>
  mean_diff_pp: number | null
  mae_pp: number | null
  p90_abs_diff_pp: number | null
  max_abs_diff_pp: number | null
  within_2pp: number
  deviations: Array<{
    region_code: number
    region_name: string
    year: number
    reported_pct: number
    computed_pct: number
    diff_pp: number
    flags: string[]
  }>
}

export type Observation = {
  id: number
  region_code: number
  year: number
  category: string
  value: number | null
  unit: string | null
  flags: string[]
  source_row_id: number | null
}

export async function apiGet<T>(
  path: string,
  params: Record<string, string | number | boolean | undefined> = {},
): Promise<Envelope<T>> {
  const url = new URL(`${BASE_URL}${path}`)
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined) url.searchParams.set(key, String(value))
  }
  const response = await fetch(url, { cache: 'no-store' })
  const body = await response.json().catch(() => null)
  if (!response.ok) {
    const message = body?.error?.message ?? `Permintaan gagal (${response.status})`
    throw new Error(message)
  }
  return body as Envelope<T>
}

export function formatNumber(value: number | null | undefined, digits = 2): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return new Intl.NumberFormat('id-ID', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(value)
}
