import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { TimeSlot } from './TimeSlot'

describe('TimeSlot', () => {
  it('renders available slot as clickable button', () => {
    render(
      <TimeSlot
        startTime="10:00"
        isAvailable={true}
        isUserAppointment={false}
        onClick={vi.fn()}
      />,
    )
    const button = screen.getByRole('button')
    expect(button).toHaveTextContent('10:00 AM')
    expect(button.className).toContain('bg-barber-mid')
  })

  it('renders unavailable slot as non-clickable div', () => {
    render(
      <TimeSlot
        startTime="10:00"
        isAvailable={false}
        isUserAppointment={false}
        onClick={vi.fn()}
      />,
    )
    expect(screen.queryByRole('button')).not.toBeInTheDocument()
    const slot = screen.getByText('10:00 AM')
    expect(slot).toHaveAttribute('aria-disabled', 'true')
  })

  it('renders user appointment slot with green background', () => {
    render(
      <TimeSlot
        startTime="10:00"
        isAvailable={false}
        isUserAppointment={true}
        onClick={vi.fn()}
      />,
    )
    const slot = screen.getByText('10:00 AM')
    expect(slot.className).toContain('bg-barber-green')
  })

  it('calls onClick when available slot is clicked', async () => {
    const onClick = vi.fn()
    render(
      <TimeSlot
        startTime="10:00"
        isAvailable={true}
        isUserAppointment={false}
        onClick={onClick}
      />,
    )
    await userEvent.click(screen.getByRole('button'))
    expect(onClick).toHaveBeenCalledOnce()
  })

  it('formats time correctly for afternoon slots', () => {
    render(
      <TimeSlot
        startTime="14:20"
        isAvailable={true}
        isUserAppointment={false}
        onClick={vi.fn()}
      />,
    )
    expect(screen.getByRole('button')).toHaveTextContent('2:20 PM')
  })
})
