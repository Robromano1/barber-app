import type { DaySlots } from '../types'
import { formatAppointmentDate } from '../utils/dates'
import { TimeSlot } from './TimeSlot'

interface DayColumnProps {
  day: DaySlots
  userAppointmentSlot: string | null
  onSlotClick: (date: string, startTime: string) => void
}

export function DayColumn({ day, userAppointmentSlot, onSlotClick }: DayColumnProps) {
  const isUserDay = userAppointmentSlot !== null

  return (
    <div className="flex flex-col gap-1">
      <div className="mb-2 rounded-t-lg bg-barber-dark px-2 py-2 text-center">
        <div className="text-sm font-bold text-barber-gold">{day.day_name}</div>
        <div className="text-xs text-barber-cream/70">{formatAppointmentDate(day.date)}</div>
      </div>
      <div className="flex flex-col gap-0.5">
        {day.slots.map((slot) => (
          <TimeSlot
            key={slot.start_time}
            startTime={slot.start_time}
            isAvailable={slot.is_available}
            isUserAppointment={isUserDay && slot.start_time === userAppointmentSlot}
            onClick={() => onSlotClick(day.date, slot.start_time)}
          />
        ))}
      </div>
    </div>
  )
}
