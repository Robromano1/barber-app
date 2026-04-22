import { useState, useCallback, useMemo } from 'react'
import { addDays } from 'date-fns'
import { getMonday, getMaxWeekStart, toISODate } from '../utils/dates'

export function useWeekNavigation() {
  const today = useMemo(() => new Date(), [])
  const currentMonday = useMemo(() => getMonday(today), [today])
  const maxWeekStart = useMemo(() => getMaxWeekStart(today), [today])

  const [weekStart, setWeekStart] = useState<Date>(currentMonday)

  const canGoBack = useMemo(
    () => weekStart.getTime() > currentMonday.getTime(),
    [weekStart, currentMonday],
  )

  const canGoForward = useMemo(
    () => addDays(weekStart, 7).getTime() <= maxWeekStart.getTime(),
    [weekStart, maxWeekStart],
  )

  const goForward = useCallback(() => {
    if (canGoForward) {
      setWeekStart((prev) => addDays(prev, 7))
    }
  }, [canGoForward])

  const goBack = useCallback(() => {
    if (canGoBack) {
      setWeekStart((prev) => addDays(prev, -7))
    }
  }, [canGoBack])

  return {
    weekStart,
    weekStartISO: toISODate(weekStart),
    canGoBack,
    canGoForward,
    goForward,
    goBack,
  }
}
