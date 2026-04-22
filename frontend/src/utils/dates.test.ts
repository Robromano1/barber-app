import { describe, it, expect } from 'vitest'
import { getMonday, getMaxWeekStart, formatSlotTime, formatWeekRange, formatAppointmentDate } from './dates'

describe('getMonday', () => {
  it('returns the same date for a Monday', () => {
    const monday = new Date(2026, 3, 20) // April 20, 2026 is Monday
    expect(getMonday(monday).getDay()).toBe(1)
    expect(getMonday(monday).getDate()).toBe(20)
  })

  it('returns previous Monday for a Wednesday', () => {
    const wednesday = new Date(2026, 3, 22) // April 22
    const result = getMonday(wednesday)
    expect(result.getDay()).toBe(1)
    expect(result.getDate()).toBe(20)
  })

  it('returns previous Monday for a Saturday', () => {
    const saturday = new Date(2026, 3, 25) // April 25
    const result = getMonday(saturday)
    expect(result.getDay()).toBe(1)
    expect(result.getDate()).toBe(20)
  })

  it('returns previous Monday for a Sunday', () => {
    const sunday = new Date(2026, 3, 26) // April 26
    const result = getMonday(sunday)
    expect(result.getDay()).toBe(1)
    expect(result.getDate()).toBe(20)
  })
})

describe('getMaxWeekStart', () => {
  it('returns a Monday roughly 3 months out', () => {
    const today = new Date(2026, 3, 22) // April 22
    const max = getMaxWeekStart(today)
    expect(max.getDay()).toBe(1) // Monday
    const daysDiff = Math.round((max.getTime() - today.getTime()) / (1000 * 60 * 60 * 24))
    expect(daysDiff).toBeGreaterThanOrEqual(80)
    expect(daysDiff).toBeLessThanOrEqual(100)
  })
})

describe('formatSlotTime', () => {
  it('formats morning time', () => {
    expect(formatSlotTime('06:00')).toBe('6:00 AM')
  })

  it('formats afternoon time', () => {
    expect(formatSlotTime('14:20')).toBe('2:20 PM')
  })

  it('formats noon', () => {
    expect(formatSlotTime('12:00')).toBe('12:00 PM')
  })

  it('formats last slot', () => {
    expect(formatSlotTime('19:40')).toBe('7:40 PM')
  })
})

describe('formatWeekRange', () => {
  it('formats week range within same month', () => {
    const monday = new Date(2026, 3, 20) // April 20
    expect(formatWeekRange(monday)).toBe('Apr 20 - 25, 2026')
  })

  it('formats week range spanning months', () => {
    const monday = new Date(2026, 3, 27) // April 27
    expect(formatWeekRange(monday)).toBe('Apr 27 - May 2, 2026')
  })
})

describe('formatAppointmentDate', () => {
  it('formats ISO date to readable format', () => {
    expect(formatAppointmentDate('2026-04-23')).toBe('April 23, 2026')
  })

  it('formats January date', () => {
    expect(formatAppointmentDate('2026-01-05')).toBe('January 5, 2026')
  })

  it('formats December date', () => {
    expect(formatAppointmentDate('2026-12-25')).toBe('December 25, 2026')
  })
})
