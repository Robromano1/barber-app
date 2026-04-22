import { formatSlotTime } from '../utils/dates'

interface TimeSlotProps {
  startTime: string
  isAvailable: boolean
  isUserAppointment: boolean
  onClick: () => void
}

export function TimeSlot({
  startTime,
  isAvailable,
  isUserAppointment,
  onClick,
}: TimeSlotProps) {
  if (isUserAppointment) {
    return (
      <div className="rounded border border-barber-green-dark bg-barber-green px-2 py-1 text-center text-xs font-medium text-white">
        {formatSlotTime(startTime)}
      </div>
    )
  }

  if (!isAvailable) {
    return (
      <div
        className="rounded bg-barber-slate/20 px-2 py-1 text-center text-xs font-medium text-barber-slate/40 cursor-not-allowed"
        aria-disabled="true"
      >
        {formatSlotTime(startTime)}
      </div>
    )
  }

  return (
    <button
      onClick={onClick}
      className="w-full rounded border border-barber-mid/30 bg-barber-mid px-2 py-1 text-center text-xs font-medium text-barber-cream transition-colors hover:bg-barber-navy hover:border-barber-gold cursor-pointer"
    >
      {formatSlotTime(startTime)}
    </button>
  )
}
