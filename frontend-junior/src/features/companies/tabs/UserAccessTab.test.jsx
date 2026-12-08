// @vitest-environment jsdom

import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'

import { createUser } from '../usersApiService'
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
  listCompanyRoles: vi.fn().mockResolvedValue([
    { id: 10, name: 'Store', is_active: true },
    { id: 20, name: 'Production', is_active: true },
    { id: 30, name: 'Archived', is_active: false },
  ]),
  createUser: vi.fn().mockResolvedValue({ id: 42 }),
}))

afterEach(cleanup)

it('creates a user with both roles selected for the active company', async () => {
  render(<UserAccessTab />)
  fireEvent.click(screen.getByRole('button', { name: /add user/i }))
  fireEvent.change(screen.getByLabelText(/username/i), { target: { value: 'new_user' } })
  fireEvent.change(screen.getByLabelText(/temporary password/i), { target: { value: 'a-strong-password' } })
  fireEvent.change(screen.getByLabelText(/first name/i), { target: { value: 'New' } })
  fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'new@example.com' } })

  fireEvent.click(screen.getByText('Select roles'))
  fireEvent.click(await screen.findByRole('checkbox', { name: 'Store' }))
  fireEvent.click(screen.getByRole('checkbox', { name: 'Production' }))
  expect(screen.queryByRole('checkbox', { name: 'Archived' })).toBeNull()
  expect(screen.getByText('2 selected')).toBeTruthy()

  fireEvent.click(screen.getByRole('button', { name: 'Create user' }))
  await waitFor(() => {
    expect(createUser).toHaveBeenCalledWith(expect.objectContaining({
      username: 'new_user',
      company_id: 7,
      role_ids: [10, 20],
    }))
  })
  expect(await screen.findByText(/roles assigned/i)).toBeTruthy()
})
