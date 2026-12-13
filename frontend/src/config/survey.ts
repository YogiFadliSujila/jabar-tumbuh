export type SurveyPoint = {
  year: number
  value: number
  source: string
}

/**
 * Provincial survey estimates used only as a context comparison.
 * They are not the same measurement system as the service reporting data.
 */
export const SURVEY_STUNTING: SurveyPoint[] = [
  { year: 2021, value: 24.5, source: 'SSGI 2021' },
  { year: 2022, value: 20.2, source: 'SSGI 2022' },
  { year: 2023, value: 21.7, source: 'SKI 2023' },
]

export const SURVEY_SOURCE = 'Kemenkes RI: SSGI 2021–2022; SKI 2023'
