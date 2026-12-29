import { describe, expect, it } from 'vitest'
import { minuteChoices, normaliseTime } from './time'

describe('times', () => {
  it('writes a time with two digits and refuses anything else', () => {
    expect(normaliseTime('9:30')).toBe('09:30')
    expect(normaliseTime(' 23:59 ')).toBe('23:59')
    for (const wrong of ['9.30', '24:00', '12:60', '930', '9:30 pm', '']) {
      expect(normaliseTime(wrong), wrong).toBeNull()
    }
  })

  it('takes the minute step from the times already used', () => {
    expect(minuteChoices(['08:30', '09:30'])).toEqual(['00', '30'])
    expect(minuteChoices(['08:00', '08:45'])).toEqual(['00', '15', '30', '45'])
    expect(minuteChoices([])).toHaveLength(12)
  })
})
