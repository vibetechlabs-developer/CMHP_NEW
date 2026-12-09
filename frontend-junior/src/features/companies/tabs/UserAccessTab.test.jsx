// @vitest-environment jsdom

import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'

import { assignUserMembership, createUser } from '../usersApiService'
import UserAccessTab from './UserAccessTab'

vi.mock('../../../hooks/useAuth', () => ({ default: () => ({ user: null }) }))
vi.mock('../../../hooks/usePermissions', () => ({
  default: () => ({ loading: false, realCompanyId: 7 }),
}))
vi.mock('./UserImportModal', () => ({ default: () => null }))
vi.mock('../usersApiService', async (importOriginal) => ({
  ...await importOriginal(),
  listUsers: vi.fn().mockResolvedValue([]),
  listCompanies: vi.fn().mockResolvedValue([]),
  assignUserMembership: vi.fn().mockResolvedValue({}),
  createUser: vi.fn().mockResolvedValue({ id: 42 }),
}))

afterEach(cleanup)

it('creates a user with the selected role and assigns active-company membership', async () => {
  render(<UserAccessTab />)
  fireEvent.click(screen.getByRole('button', { name: /add user/i }))
  fireEvent.change(screen.getByLabelText(/username/i), { target: { value: 'new_user' } })
  fireEvent.change(screen.getByLabelText(/temporary password/i), { target: { value: 'a-strong-password' } })
  fireEvent.change(screen.getByLabelText(/first name/i), { target: { value: 'New' } })
  fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'new@example.com' } })

  fireEvent.change(screen.getByLabelText(/^role$/i), { target: { value: 'PRODUCTION' } })

  fireEvent.click(screen.getByRole('button', { name: 'Create user' }))
  await waitFor(() => {
    expect(createUser).toHaveBeenCalledWith(expect.objectContaining({
      username: 'new_user',
      role: 'PRODUCTION',
    }))
  })
  expect(assignUserMembership).toHaveBeenCalledWith(42, 7)
  expect(await screen.findByText(/active company assigned/i)).toBeTruthy()
})
