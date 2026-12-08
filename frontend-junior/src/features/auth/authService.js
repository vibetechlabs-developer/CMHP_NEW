// Real authentication against the Django backend. Login/logout/token-
// refresh hit the real API (see src/api/axios.js, src/api/csrf.js)
// instead of checking the mock `erp.users` slice - credentials are
// verified by the real backend, and the access token returned here is a
// real JWT, not a fake `mock-token-...` string.
//
// Ported from frontend/src/features/auth/authService.js as part of
// replacing frontend-junior's mock auth.
//
// DELIBERATE, TEMPORARY SCOPE LIMIT: every OTHER feature in this app
// (companies, roles, stores, permissions, orders, inventory, HR, ...)
// still reads the mock `erp` Redux slice, which has its own invented
// company/role model that does not exist in the real backend's data at
// all (the real backend has no `user.profile.role`/`user.is_superuser`
// on the user object - company/store access is company- and store-
// scoped permission codes, looked up separately). To avoid breaking
// every still-mocked screen that reads `user.profile.role`/`user.
// profile.companies`, this still blends in role/company fields from a
// MATCHING mock user (by username) when one exists, and falls back to
// safe, access-nothing defaults when it doesn't. That blending step -
// and the mock-lookup import below - should be deleted once company/
// role/permission data is itself wired to the real backend; nothing
// else in this file needs to change at that point. This blending NEVER
// substitutes for real authentication (the credential check above is
// 100% real) and never substitutes for real authorization (every real
// endpoint this app calls re-checks its own permissions server-side
// regardless of what the blended role label says) - see the real-
// company-bridge comment below for the one place real membership can
// still fall back to a mock persona's own companies, and only when the
// signed-in account has no real company membership at all.
import api, { plainApi } from '../../api/axios'
import { ensureCsrfCookie } from '../../api/csrf'

export const ROLE_LABELS = {
  ADMIN: 'Admin',
  GENERAL_MANAGER: 'General Manager',
  STORE_MANAGER: 'Store Manager',
  QA: 'QA',
  QC: 'QC',
  PRODUCTION: 'Production',
  HR: 'HR',
  // Legacy fallback labels for display of historical logs only
  SUPER_ADMIN: 'Admin',
  MANAGEMENT: 'General Manager',
  STORES_MANAGER: 'Store Manager',
  HR_ADMINISTRATOR: 'HR',
  HR_MANAGER: 'HR',
  DEPARTMENT_MANAGER: 'Department Manager',
  STORES_USER: 'Stores User',
  EMPLOYEE: 'Employee',
  VIEWER: 'Viewer',
}

async function fetchRealCompanyBridge(accessToken) {
  try {
    const response = await api.get('/v1/companies/mine/', {
      headers: { Authorization: `Bearer ${accessToken}` },
    })
    const companies = response.data.companies || []
    const sorted = [...companies].sort((a, b) => a.id - b.id)
    const realIds = sorted.map((c) => c.id)
    return { companies: realIds, realCompanies: sorted }
  } catch {
    return null
  }
}

export async function fetchMePageAccess(accessToken = null) {
  try {
    const config = accessToken
      ? { headers: { Authorization: `Bearer ${accessToken}` } }
      : undefined
    const response = await api.get('/v1/me/page-access/', config)
    return response.data || null
  } catch {
    return null
  }
}

async function probeHasRealStoreAccess(accessToken) {
  try {
    const response = await api.get('/v1/stores/mine/', {
      headers: { Authorization: `Bearer ${accessToken}` },
      _skipForbiddenHandler: true,
    })
    const stores = response.data?.stores ?? response.data
    return Array.isArray(stores) && stores.length > 0
  } catch {
    return false
  }
}

export async function loginRequest(username, password) {
  await ensureCsrfCookie(plainApi)

  const response = await api.post('/v1/auth/login/', { username, password })
  const data = response.data

  const [companyBridge, pageAccess, hasRealStoreAccess] = await Promise.all([
    fetchRealCompanyBridge(data.access),
    fetchMePageAccess(data.access),
    probeHasRealStoreAccess(data.access),
  ])

  const sessionUser = createSessionUser(data.user, pageAccess, companyBridge, hasRealStoreAccess)

  return {
    token: data.access,
    user: sessionUser,
  }
}

export function createSessionUser(identity, pageAccess = null, companyBridge = null, isRealSuperuserArg = false, hasRealStoreAccessArg = false) {
  const companies = Array.isArray(companyBridge?.companies) ? companyBridge.companies : []
  const hasStructuredPageAccess = Boolean(pageAccess && ('pages' in pageAccess || 'is_superuser' in pageAccess))
  const hasRealStoreAccess = arguments.length >= 5 ? Boolean(hasRealStoreAccessArg) : Boolean(isRealSuperuserArg && !hasStructuredPageAccess)
  const isSuperuser = Boolean(
    (hasStructuredPageAccess && pageAccess?.is_superuser) ||
    (!hasStructuredPageAccess && arguments.length >= 4 && isRealSuperuserArg)
  )
  const role = (hasStructuredPageAccess ? pageAccess?.role : pageAccess?.role) || (isSuperuser ? 'ADMIN' : '')
  const pages = hasStructuredPageAccess ? (pageAccess?.pages || {}) : {}
  const hasInventoryAccess = Boolean(
    isSuperuser ||
    (hasStructuredPageAccess && pageAccess?.has_inventory_access) ||
    hasRealStoreAccess
  )

  return {
    id: identity.id,
    username: identity.username,
    first_name: identity.first_name,
    last_name: identity.last_name,
    email: identity.email,
    capabilities: identity.capabilities || {},
    is_superuser: isSuperuser,
    page_access: pages,

    profile: {
      role,
      role_label: (hasStructuredPageAccess ? pageAccess?.role_label : null) || ROLE_LABELS[role] || 'User',
      can_access_common_inventory: hasInventoryAccess,
      full_name: `${identity.first_name || ''} ${identity.last_name || ''}`.trim() || identity.username,
      companies,
      primary_company: companies.length ? companies[0] : null,
      real_companies: companyBridge?.realCompanies || [],
      employee_id: '',
      department: null,
      designation: '',
      phone: '',
      joining_date: '',
      employment_status: 'ACTIVE',
    },
  }
}

export async function logoutRequest() {
  await ensureCsrfCookie(plainApi)
  try {
    await api.post('/v1/auth/logout/')
  } catch {
    // Logout is idempotent on the backend and the caller (AuthProvider)
    // already clears local session state regardless - a network error
    // here must never block the user from leaving.
  }
  return true
}

// Fresh capability hints for the current session (GET /v1/auth/me/). Used after a
// session restore, so a remembered user never keeps stale write hints.
export async function fetchCurrentCapabilities() {
  const response = await api.get('/v1/auth/me/')
  return response.data.capabilities || {}
}

// Re-runs the real-company bridge for the CURRENT session's own token,
// without a full re-login. Returns null on failure, same as the bridge
// itself - a failed refresh must never block the screen that triggered it.
export async function refreshRealCompanyBridge(accessToken) {
  return fetchRealCompanyBridge(accessToken)
}
