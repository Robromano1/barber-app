import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { BookingForm } from './BookingForm'

function getSubmitButton() {
  return screen.getByRole('button', { name: /book appointment/i })
}

describe('BookingForm', () => {
  const defaultProps = {
    selectedDate: '2026-04-22',
    selectedTime: '10:00',
    initialName: '',
    initialPhone: '',
    onSubmit: vi.fn().mockResolvedValue(undefined),
    onCancel: vi.fn(),
    error: null,
  }

  it('renders selected slot info', () => {
    render(<BookingForm {...defaultProps} />)
    expect(screen.getByText(/April 22, 2026/)).toBeInTheDocument()
    expect(screen.getByText(/10:00 AM/)).toBeInTheDocument()
  })

  it('submit button is disabled when name is empty', () => {
    render(<BookingForm {...defaultProps} />)
    expect(getSubmitButton()).toBeDisabled()
  })

  it('submit button enables when name and phone are filled', async () => {
    render(<BookingForm {...defaultProps} />)
    await userEvent.type(screen.getByLabelText('Full Name'), 'Rob Romano')
    await userEvent.type(screen.getByLabelText('Phone Number'), '212-555-1234')
    expect(getSubmitButton()).toBeEnabled()
  })

  it('calls onSubmit with name and phone', async () => {
    const onSubmit = vi.fn().mockResolvedValue(undefined)
    render(<BookingForm {...defaultProps} onSubmit={onSubmit} />)
    await userEvent.type(screen.getByLabelText('Full Name'), 'Rob Romano')
    await userEvent.type(screen.getByLabelText('Phone Number'), '212-555-1234')
    await userEvent.click(getSubmitButton())
    expect(onSubmit).toHaveBeenCalledWith('Rob Romano', '212-555-1234')
  })

  it('calls onCancel when cancel is clicked', async () => {
    const onCancel = vi.fn()
    render(<BookingForm {...defaultProps} onCancel={onCancel} />)
    await userEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(onCancel).toHaveBeenCalledOnce()
  })

  it('pre-fills name and phone from props', () => {
    render(
      <BookingForm
        {...defaultProps}
        initialName="Rob Romano"
        initialPhone="212-555-1234"
      />,
    )
    expect(screen.getByLabelText('Full Name')).toHaveValue('Rob Romano')
    expect(screen.getByLabelText('Phone Number')).toHaveValue('212-555-1234')
  })

  it('displays error message', () => {
    render(
      <BookingForm {...defaultProps} error="This slot is no longer available" />,
    )
    expect(screen.getByRole('alert')).toHaveTextContent(
      'This slot is no longer available',
    )
  })
})
