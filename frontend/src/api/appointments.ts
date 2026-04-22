import type {
  AppointmentResponse,
  BookingRequest,
  WeekSlotsResponse,
} from '../types'

const API_BASE = '/api/v1'

export async function fetchWeekSlots(weekStart: string): Promise<WeekSlotsResponse> {
  const response = await fetch(`${API_BASE}/slots?week_start=${weekStart}`)
  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Failed to fetch schedule')
  }
  return response.json()
}

export async function createAppointment(
  request: BookingRequest,
): Promise<AppointmentResponse> {
  const response = await fetch(`${API_BASE}/appointments`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  })
  if (!response.ok) {
    const error = await response.json()
    const message =
      typeof error.detail === 'string' ? error.detail : error.detail?.message
    throw new Error(message || 'Failed to book appointment')
  }
  return response.json()
}

export async function lookupAppointment(
  fullName: string,
  phone: string,
): Promise<AppointmentResponse | null> {
  const params = new URLSearchParams({ full_name: fullName, phone })
  const response = await fetch(`${API_BASE}/appointments/lookup?${params}`)
  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Failed to look up appointment')
  }
  return response.json()
}

export async function cancelAppointment(
  appointmentId: string,
  fullName: string,
  phone: string,
): Promise<void> {
  const params = new URLSearchParams({ full_name: fullName, phone })
  const response = await fetch(
    `${API_BASE}/appointments/${appointmentId}?${params}`,
    { method: 'DELETE' },
  )
  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Failed to cancel appointment')
  }
}
