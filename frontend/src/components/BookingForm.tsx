import { useState } from 'react'
import { formatAppointmentDate, formatSlotTime } from '../utils/dates'

interface BookingFormProps {
  selectedDate: string
  selectedTime: string
  initialName: string
  initialPhone: string
  onSubmit: (fullName: string, phone: string) => Promise<void>
  onCancel: () => void
  error: string | null
}

export function BookingForm({
  selectedDate,
  selectedTime,
  initialName,
  initialPhone,
  onSubmit,
  onCancel,
  error,
}: BookingFormProps) {
  const [fullName, setFullName] = useState(initialName)
  const [phone, setPhone] = useState(initialPhone)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const isValid = fullName.trim().length >= 2 && phone.trim().length >= 7

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!isValid || isSubmitting) return
    setIsSubmitting(true)
    try {
      await onSubmit(fullName.trim(), phone.trim())
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60">
      <div className="mx-4 w-full max-w-md overflow-hidden rounded-xl bg-white shadow-2xl">
        <div className="bg-barber-dark px-6 py-4">
          <div className="barber-pole mb-3" />
          <h2 className="text-xl font-bold text-barber-cream">
            Book Appointment
          </h2>
          <p className="mt-1 text-sm text-barber-gold">
            {formatAppointmentDate(selectedDate)} at {formatSlotTime(selectedTime)}
          </p>
        </div>
        <form onSubmit={handleSubmit} className="flex flex-col gap-4 p-6">
          <div>
            <label
              htmlFor="fullName"
              className="mb-1 block text-sm font-medium text-barber-slate"
            >
              Full Name
            </label>
            <input
              id="fullName"
              type="text"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="John Doe"
              className="w-full rounded-lg border border-barber-gold/30 bg-barber-cream/50 px-3 py-2 text-barber-slate focus:border-barber-gold focus:outline-none focus:ring-1 focus:ring-barber-gold"
              required
              minLength={2}
            />
          </div>
          <div>
            <label
              htmlFor="phone"
              className="mb-1 block text-sm font-medium text-barber-slate"
            >
              Phone Number
            </label>
            <input
              id="phone"
              type="tel"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder="(212) 555-1234"
              className="w-full rounded-lg border border-barber-gold/30 bg-barber-cream/50 px-3 py-2 text-barber-slate focus:border-barber-gold focus:outline-none focus:ring-1 focus:ring-barber-gold"
              required
            />
          </div>
          {error && (
            <p className="text-sm text-barber-red" role="alert">
              {error}
            </p>
          )}
          <div className="flex gap-3">
            <button
              type="button"
              onClick={onCancel}
              className="cursor-pointer flex-1 rounded-lg border border-barber-slate/30 px-4 py-2 font-medium text-barber-slate transition-colors hover:bg-barber-cream"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={!isValid || isSubmitting}
              className="cursor-pointer flex-1 rounded-lg bg-barber-gold px-4 py-2 font-medium text-barber-dark transition-colors hover:bg-barber-gold-light disabled:cursor-not-allowed disabled:opacity-50"
            >
              {isSubmitting ? 'Booking...' : 'Book Appointment'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
