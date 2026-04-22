import { useState, useCallback } from 'react'
import { QueryClient, QueryClientProvider, useQueryClient } from '@tanstack/react-query'
import { useWeekNavigation } from './hooks/useWeekNavigation'
import { WeekNavigator } from './components/WeekNavigator'
import { WeekView } from './components/WeekView'
import { BookingForm } from './components/BookingForm'
import { AppointmentBanner } from './components/AppointmentBanner'
import { AppointmentLookup } from './components/AppointmentLookup'
import {
  createAppointment,
  cancelAppointment,
  lookupAppointment,
} from './api/appointments'
import type { AppointmentResponse } from './types'
import './index.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { staleTime: 30_000, retry: 1 },
  },
})

function Header({ compact }: { compact?: boolean }) {
  return (
    <header className="bg-barber-dark text-barber-cream">
      <div className="barber-pole" />
      <div className={compact ? 'py-4' : 'py-8'}>
        <h1
          className={`text-center font-bold tracking-wide ${compact ? 'text-2xl' : 'text-4xl'}`}
        >
          <span className="scissors-icon mr-2 text-barber-gold" />
          Scruff Barber
          <span className="scissors-icon ml-2 text-barber-gold" />
        </h1>
        <p
          className={`text-center tracking-widest uppercase ${compact ? 'mt-1 text-xs' : 'mt-2 text-sm'} text-barber-gold`}
        >
          Est. 2026 &mdash; Book with John
        </p>
      </div>
      <div className="barber-pole" />
    </header>
  )
}

function AppContent() {
  const qc = useQueryClient()
  const { weekStart, weekStartISO, canGoBack, canGoForward, goForward, goBack } =
    useWeekNavigation()

  const [userFullName, setUserFullName] = useState('')
  const [userPhone, setUserPhone] = useState('')
  const [isIdentified, setIsIdentified] = useState(false)
  const [existingAppointment, setExistingAppointment] =
    useState<AppointmentResponse | null>(null)
  const [lookupError, setLookupError] = useState<string | null>(null)

  const [selectedSlot, setSelectedSlot] = useState<{
    date: string
    time: string
  } | null>(null)
  const [bookingError, setBookingError] = useState<string | null>(null)
  const [isCancelling, setIsCancelling] = useState(false)

  const handleLookup = useCallback(async (fullName: string, phone: string) => {
    setLookupError(null)
    try {
      const appt = await lookupAppointment(fullName, phone)
      setUserFullName(fullName)
      setUserPhone(phone)
      setExistingAppointment(appt)
      setIsIdentified(true)
    } catch (err) {
      setLookupError(err instanceof Error ? err.message : 'Lookup failed')
    }
  }, [])

  const handleSlotClick = useCallback(
    (date: string, startTime: string) => {
      if (existingAppointment) return
      setBookingError(null)
      setSelectedSlot({ date, time: startTime })
    },
    [existingAppointment],
  )

  const handleBook = useCallback(
    async (fullName: string, phone: string) => {
      if (!selectedSlot) return
      setBookingError(null)
      try {
        const appt = await createAppointment({
          full_name: fullName,
          phone,
          appointment_date: selectedSlot.date,
          start_time: selectedSlot.time,
        })
        setExistingAppointment(appt)
        setUserFullName(fullName)
        setUserPhone(phone)
        setSelectedSlot(null)
        qc.invalidateQueries({ queryKey: ['slots'] })
      } catch (err) {
        setBookingError(err instanceof Error ? err.message : 'Booking failed')
      }
    },
    [selectedSlot, qc],
  )

  const handleCancel = useCallback(async () => {
    if (!existingAppointment) return
    setIsCancelling(true)
    try {
      await cancelAppointment(existingAppointment.id, userFullName, userPhone)
      setExistingAppointment(null)
      qc.invalidateQueries({ queryKey: ['slots'] })
    } catch (err) {
      console.error('Cancel failed:', err)
    } finally {
      setIsCancelling(false)
    }
  }, [existingAppointment, userFullName, userPhone, qc])

  if (!isIdentified) {
    return (
      <div className="flex min-h-screen flex-col bg-barber-cream">
        <Header />
        <main className="flex flex-1 items-center justify-center p-4">
          <AppointmentLookup onLookup={handleLookup} error={lookupError} />
        </main>
      </div>
    )
  }

  return (
    <div className="flex min-h-screen flex-col bg-barber-cream">
      <Header compact />
      <main className="flex-1 p-4">
        {existingAppointment && (
          <AppointmentBanner
            appointment={existingAppointment}
            onCancel={handleCancel}
            isCancelling={isCancelling}
          />
        )}
        {existingAppointment && (
          <p className="mb-4 text-center text-sm font-medium text-barber-red">
            You already have an appointment. Cancel it first to book a new one.
          </p>
        )}
        <WeekNavigator
          weekStart={weekStart}
          canGoBack={canGoBack}
          canGoForward={canGoForward}
          onGoBack={goBack}
          onGoForward={goForward}
        />
        <WeekView
          weekStartISO={weekStartISO}
          existingAppointment={existingAppointment}
          onSlotClick={handleSlotClick}
        />
      </main>
      {selectedSlot && (
        <BookingForm
          selectedDate={selectedSlot.date}
          selectedTime={selectedSlot.time}
          initialName={userFullName}
          initialPhone={userPhone}
          onSubmit={handleBook}
          onCancel={() => setSelectedSlot(null)}
          error={bookingError}
        />
      )}
    </div>
  )
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppContent />
    </QueryClientProvider>
  )
}
