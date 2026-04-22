import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { AppointmentBanner } from './AppointmentBanner'
import type { AppointmentResponse } from '../types'

const mockAppointment: AppointmentResponse = {
  id: 'abc-123',
  full_name: 'Rob Romano',
  phone_normalized: '+12125551234',
  appointment_date: '2026-04-22',
  start_time: '10:00',
  created_at: '2026-04-22T16:00:00Z',
}

describe('AppointmentBanner', () => {
  it('shows appointment details', () => {
    render(
      <AppointmentBanner
        appointment={mockAppointment}
        onCancel={vi.fn()}
        isCancelling={false}
      />,
    )
    expect(screen.getByText(/April 22, 2026/)).toBeInTheDocument()
    expect(screen.getByText(/10:00 AM/)).toBeInTheDocument()
    expect(screen.getByText(/Rob Romano/)).toBeInTheDocument()
  })

  it('calls onCancel when cancel button is clicked', async () => {
    const onCancel = vi.fn()
    render(
      <AppointmentBanner
        appointment={mockAppointment}
        onCancel={onCancel}
        isCancelling={false}
      />,
    )
    await userEvent.click(screen.getByText('Cancel'))
    expect(onCancel).toHaveBeenCalledOnce()
  })

  it('shows cancelling state', () => {
    render(
      <AppointmentBanner
        appointment={mockAppointment}
        onCancel={vi.fn()}
        isCancelling={true}
      />,
    )
    expect(screen.getByText('Cancelling...')).toBeDisabled()
  })
})
