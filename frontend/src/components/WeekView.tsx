import { useQuery } from '@tanstack/react-query'
import { fetchWeekSlots } from '../api/appointments'
import type { AppointmentResponse } from '../types'
import { DayColumn } from './DayColumn'

interface WeekViewProps {
  weekStartISO: string
  existingAppointment: AppointmentResponse | null
  onSlotClick: (date: string, startTime: string) => void
}

export function WeekView({
  weekStartISO,
  existingAppointment,
  onSlotClick,
}: WeekViewProps) {
  const { data, isLoading, error } = useQuery({
    queryKey: ['slots', weekStartISO],
    queryFn: () => fetchWeekSlots(weekStartISO),
  })

  if (isLoading) {
    return (
      <div className="py-12 text-center text-gray-500">Loading schedule...</div>
    )
  }

  if (error) {
    return (
      <div className="py-12 text-center text-red-500">
        Failed to load schedule. Please try again.
      </div>
    )
  }

  if (!data) return null

  return (
    <div className="grid grid-cols-6 gap-2 overflow-x-auto">
      {data.days.map((day) => {
        const userSlotOnThisDay =
          existingAppointment?.appointment_date === day.date
            ? existingAppointment.start_time
            : null

        return (
          <DayColumn
            key={day.date}
            day={day}
            userAppointmentSlot={userSlotOnThisDay}
            onSlotClick={onSlotClick}
          />
        )
      })}
    </div>
  )
}
