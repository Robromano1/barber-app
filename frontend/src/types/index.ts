export interface SlotInfo {
  start_time: string
  is_available: boolean
}

export interface DaySlots {
  date: string
  day_name: string
  slots: SlotInfo[]
}

export interface WeekSlotsResponse {
  week_start: string
  days: DaySlots[]
}

export interface AppointmentResponse {
  id: string
  full_name: string
  phone_normalized: string
  appointment_date: string
  start_time: string
  created_at: string
}

export interface BookingRequest {
  full_name: string
  phone: string
  appointment_date: string
  start_time: string
}
