import { startOfWeek, addMonths, addDays, format } from 'date-fns'

export function getMonday(date: Date): Date {
  return startOfWeek(date, { weekStartsOn: 1 })
}

export function getMaxWeekStart(today: Date): Date {
  const threeMonthsOut = addMonths(today, 3)
  return getMonday(threeMonthsOut)
}

export function formatWeekRange(weekStart: Date): string {
  const weekEnd = addDays(weekStart, 5)
  const startStr = format(weekStart, 'MMM d')
  const endStr =
    weekStart.getMonth() === weekEnd.getMonth()
      ? format(weekEnd, 'd, yyyy')
      : format(weekEnd, 'MMM d, yyyy')
  return `${startStr} - ${endStr}`
}

export function formatSlotTime(time: string): string {
  const [hours, minutes] = time.split(':').map(Number)
  const period = hours >= 12 ? 'PM' : 'AM'
  const displayHour = hours === 0 ? 12 : hours > 12 ? hours - 12 : hours
  return `${displayHour}:${minutes.toString().padStart(2, '0')} ${period}`
}

export function formatAppointmentDate(isoDate: string): string {
  const [year, month, day] = isoDate.split('-').map(Number)
  return format(new Date(year, month - 1, day), 'MMMM d, yyyy')
}

export function toISODate(date: Date): string {
  return format(date, 'yyyy-MM-dd')
}
