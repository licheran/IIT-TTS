/** Times as the workbook writes them: `HH:MM`, 24-hour, whatever the browser's locale. */

const TIME = /^(\d{1,2}):(\d{2})$/

/** `9:30` and `09:30` as `09:30`; null for anything that is not a time of day. */
export function normaliseTime(text: string): string | null {
  const found = TIME.exec(text.trim())
  if (!found) return null
  const hour = Number(found[1])
  const minute = Number(found[2])
  if (hour > 23 || minute > 59) return null
  return `${String(hour).padStart(2, '0')}:${String(minute).padStart(2, '0')}`
}

export const timeProblem = (text: string): string =>
  `"${text}" is not a time; use HH:MM, 24-hour, for example 09:30`

export const HOURS = Array.from({ length: 24 }, (_, i) => String(i).padStart(2, '0'))

/** The minutes to offer: the step the times already used have in common, 5 when there are none. */
export function minuteChoices(used: string[]): string[] {
  const gcd = (a: number, b: number): number => (b === 0 ? a : gcd(b, a % b))
  const minutes = used.flatMap((t) => {
    const normal = normaliseTime(t)
    return normal ? [Number(normal.slice(3))] : []
  })
  const common = minutes.length > 0 ? minutes.reduce(gcd, 60) : 5
  const step = common >= 5 ? common : 5
  return Array.from({ length: Math.ceil(60 / step) }, (_, i) => String(i * step).padStart(2, '0'))
}
