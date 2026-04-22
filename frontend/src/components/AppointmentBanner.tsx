import type { AppointmentResponse } from '../types'
import { formatAppointmentDate, formatSlotTime } from '../utils/dates'

interface AppointmentBannerProps {
  appointment: AppointmentResponse
  onCancel: () => void
  isCancelling: boolean
}

export function AppointmentBanner({
  appointment,
  onCancel,
  isCancelling,
}: AppointmentBannerProps) {
  return (
    <div className="mx-auto mb-4 flex max-w-2xl items-center justify-between rounded-lg border border-barber-green-dark/30 bg-barber-green/10 px-4 py-3">
      <div>
        <p className="font-medium text-barber-green-dark">
          Your appointment: {formatAppointmentDate(appointment.appointment_date)} at{' '}
          {formatSlotTime(appointment.start_time)}
        </p>
        <p className="text-sm text-barber-green-dark/70">
          Booked as {appointment.full_name}
        </p>
      </div>
      <button
        onClick={onCancel}
        disabled={isCancelling}
        className="cursor-pointer rounded-lg bg-barber-red px-3 py-1.5 text-sm font-medium text-white transition-colors hover:bg-barber-red-light disabled:opacity-50"
      >
        {isCancelling ? 'Cancelling...' : 'Cancel'}
      </button>
    </div>
  )
}
