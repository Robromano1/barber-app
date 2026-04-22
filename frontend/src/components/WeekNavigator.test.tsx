import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { WeekNavigator } from './WeekNavigator'

describe('WeekNavigator', () => {
  const defaultProps = {
    weekStart: new Date(2026, 3, 20), // Monday April 20, 2026
    canGoBack: false,
    canGoForward: true,
    onGoBack: vi.fn(),
    onGoForward: vi.fn(),
  }

  it('renders the week range', () => {
    render(<WeekNavigator {...defaultProps} />)
    expect(screen.getByText('Apr 20 - 25, 2026')).toBeInTheDocument()
  })

  it('disables prev button when canGoBack is false', () => {
    render(<WeekNavigator {...defaultProps} canGoBack={false} />)
    expect(screen.getByLabelText('Previous week')).toBeDisabled()
  })

  it('enables prev button when canGoBack is true', () => {
    render(<WeekNavigator {...defaultProps} canGoBack={true} />)
    expect(screen.getByLabelText('Previous week')).toBeEnabled()
  })

  it('disables next button when canGoForward is false', () => {
    render(<WeekNavigator {...defaultProps} canGoForward={false} />)
    expect(screen.getByLabelText('Next week')).toBeDisabled()
  })

  it('calls onGoForward when next is clicked', async () => {
    const onGoForward = vi.fn()
    render(<WeekNavigator {...defaultProps} onGoForward={onGoForward} />)
    await userEvent.click(screen.getByLabelText('Next week'))
    expect(onGoForward).toHaveBeenCalledOnce()
  })

  it('calls onGoBack when prev is clicked', async () => {
    const onGoBack = vi.fn()
    render(<WeekNavigator {...defaultProps} canGoBack={true} onGoBack={onGoBack} />)
    await userEvent.click(screen.getByLabelText('Previous week'))
    expect(onGoBack).toHaveBeenCalledOnce()
  })
})
