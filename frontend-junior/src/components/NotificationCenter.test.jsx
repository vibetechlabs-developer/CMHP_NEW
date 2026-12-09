import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemoryRouter } from 'react-router-dom'
import NotificationCenter from './NotificationCenter'
import ToastContainer from './ToastContainer'
import { addNotification } from '../utils/notifications'

const { user } = vi.hoisted(() => ({ user: { id: 42 } }))
vi.mock('../hooks/useAuth', () => ({ default: () => ({ user }) }))
vi.mock('../hooks/useWorkspace', () => ({ default: () => ({ activeWorkspace: 'test' }) }))
vi.mock('../store/store', () => ({
  store: { getState: () => ({ erp: {} }), subscribe: () => () => {} },
}))
vi.mock('../features/hrms/payrollPayments', () => ({
  getPayrollPayments: () => [{
    userId: user.id,
    status: 'PAID',
    month: new Date().toISOString().slice(0, 7),
  }],
}))

afterEach(() => {
  cleanup()
  localStorage.clear()
})

function openInbox() {
  render(<MemoryRouter><NotificationCenter /><ToastContainer /></MemoryRouter>)
  fireEvent.click(screen.getByRole('button', { name: 'Notifications' }))
}

it('marks all notifications read and persists Clear for generated alerts', () => {
  addNotification({ userId: user.id, workspace: 'test', type: 'leave', title: 'Leave submitted' })

  openInbox()
  expect(screen.getByText('2 unread')).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Leave' }))
  expect(screen.queryByText('Salary paid')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Mark all read' }))
  expect(screen.getByText('All caught up')).toBeTruthy()

  fireEvent.click(screen.getByRole('button', { name: 'Clear' }))
  expect(document.querySelector('.cmhp-toast')).toBeNull()
  cleanup()

  openInbox()
  expect(screen.getByText('No new notifications')).toBeTruthy()
  expect(screen.queryByText('QC Release Pending')).toBeNull()
})
