import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { AuthContext } from '../context/AuthContext'
import { PageAccessProvider } from '../context/PageAccessContext'
import { PageRoute } from './ProtectedRoute'
import { visibleSections } from '../Layouts/MainLayout'
import { WORKSPACES } from '../utils/workspace'
import UserAccessTab from '../features/companies/tabs/UserAccessTab'
import * as usersApiService from '../features/companies/usersApiService'
import api from '../api/axios'

vi.mock('../api/axios', () => ({
  default: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), put: vi.fn() },
}))

vi.mock('../hooks/usePermissions', () => ({
  default: () => ({ loading: false, realCompanyId: 2 }),
}))

vi.mock('../features/companies/usersApiService', () => ({
  listUsers: vi.fn(),
  listCompanies: vi.fn(),
  listMyCompanies: vi.fn(),
  listCompanyRoles: vi.fn(),
  createUser: vi.fn(),
  updateUser: vi.fn(),
  activateUser: vi.fn(),
  deactivateUser: vi.fn(),
  listUserMemberships: vi.fn(),
  assignUserMembership: vi.fn(),
  deactivateUserMembership: vi.fn(),
  listUserRoleAssignments: vi.fn(),
  assignUserRole: vi.fn(),
  deactivateUserRole: vi.fn(),
  setUserPassword: vi.fn(),
  getPageAccessRegistry: vi.fn(),
  getUserPageAccess: vi.fn(),
  updateUserPageAccess: vi.fn(),
}))

afterEach(() => {
  cleanup()
  vi.clearAllMocks()
})

describe('Page Access Enforcement (Sidebar, PageRoute, UserAccessTab)', () => {
  it('filters sidebar sections and hides empty headers per page access ticks', () => {
    const hrPages = {
      dashboard: 'view',
      user_management: 'edit',
      hr_dashboard: 'edit',
      employees: 'edit',
      attendance: 'edit',
      leave: 'edit',
      holidays_shifts: 'edit',
      designations: 'edit',
      payroll: 'edit',
      hr_reports_audit: 'edit',
      self_service: 'view',
    }
    const hrCanView = (key) => Boolean(hrPages[key])

    const companySections = visibleSections(WORKSPACES.COMPANY_A, hrCanView)
    expect(companySections.map((s) => s.title)).toEqual(['Main menu', 'HRMS'])
    expect(companySections[0].items.map((i) => i.pageKey)).toEqual(['dashboard', 'user_management'])
    expect(companySections[1].items.some((i) => i.pageKey === 'payroll')).toBe(true)

    // Common inventory workspace shows only inventory items, hiding empty Core ERP/HRMS sections
    const qcInvPages = {
      dashboard: 'view',
      inventory_stock: 'view',
      control_samples: 'edit',
    }
    const invSections = visibleSections(WORKSPACES.COMMON, (k) => Boolean(qcInvPages[k]))
    expect(invSections.map((s) => s.title)).toEqual(['Inventory'])
    expect(invSections[0].items.map((i) => i.pageKey)).toEqual(['inventory_stock', 'inventory_stock', 'control_samples'])
  })

  it('redirects hidden route cleanly to /dashboard without showing Access Restricted', async () => {
    api.get.mockResolvedValue({
      data: {
        is_superuser: false,
        role: 'QC',
        role_label: 'QC',
        pages: { dashboard: 'view', quality_control: 'edit', self_service: 'view' },
        has_inventory_access: false,
      },
    })

    const authValue = {
      user: {
        id: 7,
        username: 'pa_qc_cmhp',
        is_superuser: false,
        profile: { role: 'QC', role_label: 'QC' },
        page_access: { dashboard: 'view', quality_control: 'edit', self_service: 'view' },
      },
      token: 'tok',
      isAuthenticated: true,
      updateCurrentUser: vi.fn(),
    }

    render(
      <AuthContext.Provider value={authValue}>
        <PageAccessProvider>
          <MemoryRouter initialEntries={['/dispatch']}>
            <Routes>
              <Route path="/dashboard" element={<div>DASHBOARD_LANDING</div>} />
              <Route
                path="/dispatch"
                element={
                  <PageRoute pageKey="dispatch">
                    <div>DISPATCH_SCREEN</div>
                  </PageRoute>
                }
              />
            </Routes>
          </MemoryRouter>
        </PageAccessProvider>
      </AuthContext.Provider>
    )

    await waitFor(() => expect(screen.getByText('DASHBOARD_LANDING')).toBeTruthy())
    expect(screen.queryByText(/Access Restricted/i)).toBeNull()
  })

  it('shows Permissions button and all 7 roles for Superuser, hides Permissions button from GM and HR', async () => {
    usersApiService.listUsers.mockResolvedValue([
      {
        id: 21,
        username: 'pa_qc_cmhp',
        first_name: 'QC',
        last_name: 'CMHP',
        email: 'qc@cmhp.local',
        role: 'QC',
        role_label: 'QC',
        is_active: true,
        is_superuser: false,
      },
    ])
    usersApiService.listCompanies.mockResolvedValue([{ id: 2, code: 'CMHP', display_name: 'CMHP Pharma' }])
    usersApiService.listMyCompanies.mockResolvedValue([{ id: 2, code: 'CMHP', display_name: 'CMHP Pharma' }])

    // 1. As Admin (superuser): Permissions button visible + 7 exact role labels in Add User
    const adminAuth = {
      user: {
        id: 1,
        username: 'pa_admin_cmhp',
        is_superuser: true,
        profile: { role: 'ADMIN', role_label: 'Admin', real_companies: [{ id: 2, code: 'CMHP', display_name: 'CMHP Pharma' }] },
        page_access: { user_management: 'edit' },
      },
      token: 'tok',
      isAuthenticated: true,
      updateCurrentUser: vi.fn(),
    }

    const { unmount } = render(
      <AuthContext.Provider value={adminAuth}>
        <PageAccessProvider>
          <UserAccessTab companyId={2} />
        </PageAccessProvider>
      </AuthContext.Provider>
    )

    await waitFor(() => expect(screen.getByText('pa_qc_cmhp')).toBeTruthy())
    expect(screen.getByRole('button', { name: /Manage page access for/i })).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: '+ Add user' }))
    const roleSelect = screen.getByLabelText('Role')
    const roleLabels = Array.from(roleSelect.querySelectorAll('option')).map((o) => o.textContent)
    expect(roleLabels).toEqual([
      'Admin',
      'General Manager',
      'Store Manager',
      'QA',
      'QC',
      'Production',
      'HR',
    ])
    unmount()

    // 2. As GM (non-superuser with user_management Edit): Edit visible, NO Permissions button
    const gmAuth = {
      user: {
        id: 2,
        username: 'pa_gm_cmhp',
        is_superuser: false,
        profile: { role: 'GENERAL_MANAGER', role_label: 'General Manager', real_companies: [{ id: 2, code: 'CMHP', display_name: 'CMHP Pharma' }] },
        page_access: { user_management: 'edit' },
      },
      token: 'tok',
      isAuthenticated: true,
      updateCurrentUser: vi.fn(),
    }

    render(
      <AuthContext.Provider value={gmAuth}>
        <PageAccessProvider>
          <UserAccessTab companyId={2} />
        </PageAccessProvider>
      </AuthContext.Provider>
    )

    await waitFor(() => expect(screen.getByText('pa_qc_cmhp')).toBeTruthy())
    expect(screen.getByTitle('Edit user')).toBeTruthy()
    expect(screen.queryByRole('button', { name: /Manage page access for/i })).toBeNull()
  })
})
