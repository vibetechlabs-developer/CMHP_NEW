import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import ManagePageAccessModal from './ManagePageAccessModal'
import * as usersApiService from '../usersApiService'
import * as confirmProvider from '../../../components/ConfirmProvider'
import * as notifications from '../../../utils/notifications'

vi.mock('../usersApiService', () => ({
  getPageAccessRegistry: vi.fn(),
  getUserPageAccess: vi.fn(),
  updateUserPageAccess: vi.fn(),
}))

const MOCK_REGISTRY = {
  roles: [
    { code: 'ADMIN', label: 'Admin' },
    { code: 'QC', label: 'QC' },
  ],
  groups: [
    { key: 'core_erp', label: 'Core ERP' },
    { key: 'common_inventory', label: 'Common Inventory' },
    { key: 'hrms', label: 'HRMS' },
  ],
  pages: [
    { key: 'dashboard', label: 'Dashboard', group: 'core_erp', display_route: '/dashboard', routes: ['/dashboard'] },
    { key: 'dispatch', label: 'Dispatch', group: 'core_erp', display_route: '/dispatch', routes: ['/dispatch'] },
    { key: 'inventory_stock', label: 'Stock & Inventory', group: 'common_inventory', display_route: '/inventory', routes: ['/inventory'] },
    { key: 'attendance', label: 'Attendance', group: 'hrms', display_route: '/hrms/attendance', routes: ['/hrms/attendance'], helper_text: 'View = own only · Edit = manage team' },
    { key: 'leave', label: 'Leave', group: 'hrms', display_route: '/hrms/leave', routes: ['/hrms/leave'], helper_text: 'View = own only · Edit = manage team' },
  ],
  role_defaults: {
    QC: {
      dashboard: 'view',
      dispatch: 'view',
      inventory_stock: 'view',
      attendance: 'view',
      leave: 'view',
    },
    ADMIN: {
      dashboard: 'edit',
      dispatch: 'edit',
      inventory_stock: 'edit',
      attendance: 'edit',
      leave: 'edit',
    },
  },
  stores: [{ id: 5, code: 'MAINWH', name: 'Main Warehouse' }],
}

const MOCK_USER_ACCESS = {
  user: {
    id: 42,
    username: 'qc_user',
    email: 'qc@cmhp.local',
    first_name: 'Neha',
    last_name: 'Patel',
    full_name: 'Neha Patel',
    role: 'QC',
    role_label: 'QC',
    is_superuser: false,
  },
  pages: {
    dashboard: 'view',
    dispatch: 'view',
    inventory_stock: 'view',
    attendance: 'view',
    leave: 'view',
  },
  role_defaults: MOCK_REGISTRY.role_defaults.QC,
  stores: [{ id: 5, code: 'MAINWH', name: 'Main Warehouse' }],
  active_store_ids: [5],
  has_inventory_access: true,
}

beforeEach(() => {
  vi.clearAllMocks()
  usersApiService.getPageAccessRegistry.mockResolvedValue(MOCK_REGISTRY)
  usersApiService.getUserPageAccess.mockResolvedValue(MOCK_USER_ACCESS)
  usersApiService.updateUserPageAccess.mockResolvedValue(MOCK_USER_ACCESS)
})

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

describe('ManagePageAccessModal', () => {
  it('enforces Edit auto-ticks View, View untick clears Edit, Custom tag, Hidden tag, and Save Changes', async () => {
    const notifySpy = vi.spyOn(notifications, 'notifySuccess').mockImplementation(() => {})
    const onClose = vi.fn()
    const onSaved = vi.fn()

    render(
      <ManagePageAccessModal
        user={{ id: 42, username: 'qc_user', role: 'QC', role_label: 'QC' }}
        onClose={onClose}
        onSaved={onSaved}
      />
    )

    await waitFor(() => expect(screen.getByText('Manage Page Access')).toBeTruthy())
    expect(screen.getByText('5 pages visible · 0 editable')).toBeTruthy()
    expect(screen.getAllByText('View = own only · Edit = manage team')).toHaveLength(2)

    const saveBtn = screen.getByRole('button', { name: 'Save Changes' })
    expect(saveBtn.disabled).toBe(true)

    const dispatchEdit = screen.getByLabelText('Edit Dispatch')
    const dispatchView = screen.getByLabelText('View Dispatch')
    expect(dispatchEdit.checked).toBe(false)
    expect(dispatchView.checked).toBe(true)

    // Tick Edit on Dispatch -> keeps View ticked and shows Custom tag + summary updates
    fireEvent.click(dispatchEdit)
    expect(dispatchEdit.checked).toBe(true)
    expect(dispatchView.checked).toBe(true)
    expect(screen.getByText('5 pages visible · 1 editable')).toBeTruthy()
    expect(screen.getByText('Custom')).toBeTruthy()
    expect(saveBtn.disabled).toBe(false)

    // Unticking View on Dispatch clears Edit and marks Hidden
    fireEvent.click(dispatchView)
    expect(dispatchView.checked).toBe(false)
    expect(dispatchEdit.checked).toBe(false)
    expect(screen.getByText('Hidden')).toBeTruthy()

    // Re-tick Edit directly -> auto-ticks View too
    fireEvent.click(dispatchEdit)
    expect(dispatchView.checked).toBe(true)
    expect(dispatchEdit.checked).toBe(true)

    fireEvent.click(saveBtn)
    await waitFor(() => expect(usersApiService.updateUserPageAccess).toHaveBeenCalledTimes(1))
    expect(usersApiService.updateUserPageAccess).toHaveBeenCalledWith(42, {
      pages: expect.objectContaining({ dispatch: 'edit' }),
    })
    expect(notifySpy).toHaveBeenCalledWith('Permissions updated for Neha Patel')
    expect(onSaved).toHaveBeenCalledWith('Neha Patel')
    expect(onClose).toHaveBeenCalled()
  })

  it('locks all checkboxes and shows Admin note for superuser targets', async () => {
    usersApiService.getUserPageAccess.mockResolvedValue({
      ...MOCK_USER_ACCESS,
      user: {
        id: 1,
        username: 'admin',
        full_name: 'Admin User',
        role: 'ADMIN',
        role_label: 'Admin',
        is_superuser: true,
      },
      pages: MOCK_REGISTRY.role_defaults.ADMIN,
    })

    render(
      <ManagePageAccessModal
        user={{ id: 1, username: 'admin', is_superuser: true }}
        onClose={vi.fn()}
      />
    )

    await waitFor(() => expect(screen.getByText('Admin always has full access.')).toBeTruthy())
    expect(screen.getByLabelText('Edit Dispatch').disabled).toBe(true)
    expect(screen.queryByRole('button', { name: 'Save Changes' })).toBeNull()
  })

  it('asks for confirmation via confirmAction before discarding unsaved changes', async () => {
    const confirmSpy = vi.spyOn(confirmProvider, 'confirmAction').mockResolvedValue(false)
    const onClose = vi.fn()

    render(
      <ManagePageAccessModal
        user={{ id: 42, username: 'qc_user' }}
        onClose={onClose}
      />
    )

    await waitFor(() => expect(screen.getByLabelText('Edit Dispatch')).toBeTruthy())
    fireEvent.click(screen.getByLabelText('Edit Dispatch'))
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

    await waitFor(() => expect(confirmSpy).toHaveBeenCalledTimes(1))
    expect(onClose).not.toHaveBeenCalled()
  })

  it('requires store selection when multiple stores exist and inventory access is enabled without membership', async () => {
    usersApiService.getUserPageAccess.mockResolvedValue({
      ...MOCK_USER_ACCESS,
      pages: {
        ...MOCK_USER_ACCESS.pages,
        inventory_stock: 'none',
      },
      stores: [
        { id: 5, code: 'MAINWH', name: 'Main Warehouse' },
        { id: 6, code: 'SECWH', name: 'Secondary Store' },
      ],
      active_store_ids: [],
      has_inventory_access: false,
    })

    render(
      <ManagePageAccessModal
        user={{ id: 42, username: 'qc_user' }}
        onClose={vi.fn()}
      />
    )

    await waitFor(() => expect(screen.getByLabelText('View Stock & Inventory')).toBeTruthy())
    expect(screen.queryByLabelText('Assign Shared Store for Inventory Access *')).toBeNull()

    fireEvent.click(screen.getByLabelText('View Stock & Inventory'))
    const storeSelect = screen.getByLabelText('Assign Shared Store for Inventory Access *')
    expect(storeSelect).toBeTruthy()

    fireEvent.change(storeSelect, { target: { value: '6' } })
    fireEvent.click(screen.getByRole('button', { name: 'Save Changes' }))

    await waitFor(() =>
      expect(usersApiService.updateUserPageAccess).toHaveBeenCalledWith(42, {
        pages: expect.objectContaining({ inventory_stock: 'view' }),
        store_id: 6,
      })
    )
  })
})
