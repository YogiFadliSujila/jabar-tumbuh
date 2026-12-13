import {
  COUNT_2024_WARNING,
  COUNT_CHART_ALTERNATE_YEAR,
  COUNT_CHART_DEFAULT_YEAR,
} from '../config/chartYears'

type Props = {
  value: number
  onChange: (year: number) => void
}

/** Count-based charts default to 2023; 2024 stays available with a warning. */
export default function CountYearControl({ value, onChange }: Props) {
  return (
    <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm">
      <label className="flex flex-wrap items-center gap-2">
        <span className="font-medium text-slate-700">Tahun data jumlah</span>
        <select
          className="rounded-md border border-slate-300 bg-white px-2 py-1"
          value={value}
          onChange={(event) => onChange(Number(event.target.value))}
        >
          <option value={COUNT_CHART_DEFAULT_YEAR}>{COUNT_CHART_DEFAULT_YEAR}</option>
          <option value={COUNT_CHART_ALTERNATE_YEAR}>{COUNT_CHART_ALTERNATE_YEAR}</option>
        </select>
      </label>
      {value === COUNT_CHART_ALTERNATE_YEAR && (
        <p className="mt-2 text-xs text-amber-800">{COUNT_2024_WARNING}</p>
      )}
    </div>
  )
}
