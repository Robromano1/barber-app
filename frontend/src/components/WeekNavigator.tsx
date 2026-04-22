import { formatWeekRange } from '../utils/dates'

interface WeekNavigatorProps {
  weekStart: Date
  canGoBack: boolean
  canGoForward: boolean
  onGoBack: () => void
  onGoForward: () => void
}

export function WeekNavigator({
  weekStart,
  canGoBack,
  canGoForward,
  onGoBack,
  onGoForward,
}: WeekNavigatorProps) {
  return (
    <div className="flex items-center justify-center gap-4 py-4">
      <button
        onClick={onGoBack}
        disabled={!canGoBack}
        aria-label="Previous week"
        className="cursor-pointer rounded-lg bg-barber-navy px-4 py-2 font-medium text-barber-cream transition-colors hover:bg-barber-mid disabled:cursor-not-allowed disabled:opacity-40"
      >
        &larr; Prev
      </button>
      <span className="min-w-64 text-center text-lg font-semibold text-barber-slate">
        {formatWeekRange(weekStart)}
      </span>
      <button
        onClick={onGoForward}
        disabled={!canGoForward}
        aria-label="Next week"
        className="cursor-pointer rounded-lg bg-barber-navy px-4 py-2 font-medium text-barber-cream transition-colors hover:bg-barber-mid disabled:cursor-not-allowed disabled:opacity-40"
      >
        Next &rarr;
      </button>
    </div>
  )
}
