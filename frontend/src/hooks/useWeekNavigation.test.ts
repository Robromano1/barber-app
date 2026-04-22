import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { renderHook, act } from '@testing-library/react'
import { useWeekNavigation } from './useWeekNavigation'

describe('useWeekNavigation', () => {
  beforeEach(() => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date(2026, 3, 22)) // Wednesday April 22, 2026
  })

  afterEach(() => {
    vi.useRealTimers()
  })

  it('initializes to current week Monday', () => {
    const { result } = renderHook(() => useWeekNavigation())
    expect(result.current.weekStart.getDate()).toBe(20) // Monday April 20
    expect(result.current.weekStart.getDay()).toBe(1) // Monday
  })

  it('cannot go back from current week', () => {
    const { result } = renderHook(() => useWeekNavigation())
    expect(result.current.canGoBack).toBe(false)
  })

  it('can go forward from current week', () => {
    const { result } = renderHook(() => useWeekNavigation())
    expect(result.current.canGoForward).toBe(true)
  })

  it('advances by 7 days on goForward', () => {
    const { result } = renderHook(() => useWeekNavigation())
    act(() => result.current.goForward())
    expect(result.current.weekStart.getDate()).toBe(27) // April 27
    expect(result.current.canGoBack).toBe(true)
  })

  it('retreats by 7 days on goBack', () => {
    const { result } = renderHook(() => useWeekNavigation())
    act(() => result.current.goForward())
    act(() => result.current.goBack())
    expect(result.current.weekStart.getDate()).toBe(20) // Back to April 20
  })

  it('does not go back past current week', () => {
    const { result } = renderHook(() => useWeekNavigation())
    act(() => result.current.goBack()) // Should be no-op
    expect(result.current.weekStart.getDate()).toBe(20)
  })

  it('disables forward at 3-month boundary', () => {
    const { result } = renderHook(() => useWeekNavigation())
    // Navigate forward ~13 weeks to approach the 3-month limit
    for (let i = 0; i < 20; i++) {
      if (!result.current.canGoForward) break
      act(() => result.current.goForward())
    }
    expect(result.current.canGoForward).toBe(false)
  })

  it('provides ISO date string', () => {
    const { result } = renderHook(() => useWeekNavigation())
    expect(result.current.weekStartISO).toBe('2026-04-20')
  })
})
