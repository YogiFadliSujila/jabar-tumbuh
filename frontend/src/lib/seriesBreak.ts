export type SeriesObservation = {
  region_code: number
  year: number
  value: number | null
  flags: string[]
}

export type SeriesBreakEvent = {
  region_code: number
  year: number
  previous_year: number
  value: number
  previous_value: number
  value_change: number
  denominator: number
  previous_denominator: number
  denominator_change: number
}

const SEVERE_FLAGS = new Set([
  'suspect_zero',
  'negative',
  'bad_denominator',
  'denominator_volatility',
  'over_100_invalid',
  'ceiling_100',
])

export const SERIES_BREAK_CHANGE_MIN = 0.5
export const SERIES_BREAK_DENOMINATOR_CHANGE_MAX = 0.1
export const SERIES_BREAK_CARRY_YEARS = 1

function usable(row: SeriesObservation | undefined): row is SeriesObservation {
  return Boolean(
    row &&
      row.value !== null &&
      row.value > 0 &&
      !row.flags.some((flag) => SEVERE_FLAGS.has(flag)),
  )
}

/**
 * Detect a sharp year-over-year change in the reported value while the
 * weighing denominator moves by at most 10%. Mirrors the API diagnostic.
 */
export function detectSeriesBreaks(
  points: SeriesObservation[],
  denominators: SeriesObservation[],
): SeriesBreakEvent[] {
  const denominatorIndex = new Map<string, SeriesObservation>()
  for (const row of denominators) {
    if (usable(row)) {
      denominatorIndex.set(`${row.region_code}:${row.year}`, row)
    }
  }

  const byRegion = new Map<number, SeriesObservation[]>()
  for (const row of points) {
    const group = byRegion.get(row.region_code) ?? []
    group.push(row)
    byRegion.set(row.region_code, group)
  }

  const events: SeriesBreakEvent[] = []
  for (const [regionCode, rows] of byRegion) {
    const ordered = [...rows].sort((a, b) => a.year - b.year)
    let previous: SeriesObservation | undefined
    for (const current of ordered) {
      if (!usable(current)) {
        previous = undefined
        continue
      }
      const previousDenominator = previous
        ? denominatorIndex.get(`${regionCode}:${previous.year}`)
        : undefined
      const currentDenominator = denominatorIndex.get(`${regionCode}:${current.year}`)
      if (
        previous &&
        previousDenominator?.value &&
        currentDenominator?.value &&
        current.year === previous.year + 1
      ) {
        const valueChange = (current.value as number) / (previous.value as number) - 1
        const denominatorChange =
          currentDenominator.value / previousDenominator.value - 1
        if (
          Math.abs(denominatorChange) <= SERIES_BREAK_DENOMINATOR_CHANGE_MAX + 1e-12 &&
          Math.abs(valueChange) >= SERIES_BREAK_CHANGE_MIN
        ) {
          events.push({
            region_code: regionCode,
            year: current.year,
            previous_year: previous.year,
            value: current.value as number,
            previous_value: previous.value as number,
            value_change: valueChange,
            denominator: currentDenominator.value,
            previous_denominator: previousDenominator.value,
            denominator_change: denominatorChange,
          })
        }
      }
      previous = current
    }
  }
  return events.sort((a, b) => a.year - b.year || a.region_code - b.region_code)
}

/** Mark the break year and the configured number of following years. */
export function breakYearFor(
  events: SeriesBreakEvent[],
  regionCode: number,
  year: number,
  carryYears = SERIES_BREAK_CARRY_YEARS,
): number | undefined {
  const matches = events.filter(
    (event) =>
      event.region_code === regionCode &&
      event.year <= year &&
      year <= event.year + carryYears,
  )
  return matches.length ? Math.max(...matches.map((event) => event.year)) : undefined
}

/** Break years inside a period; used for endpoint-change charts. */
export function breakYearsInPeriod(
  events: SeriesBreakEvent[],
  regionCode: number,
  fromYear: number,
  toYear: number,
): number[] {
  return events
    .filter(
      (event) =>
        event.region_code === regionCode &&
        fromYear < event.year &&
        event.year <= toYear,
    )
    .map((event) => event.year)
    .sort((a, b) => a - b)
}

export function formatBreakYears(years: number[] | undefined | null): string {
  if (!years || years.length === 0) return '—'
  return `Patahan ${years.join(', ')}`
}
