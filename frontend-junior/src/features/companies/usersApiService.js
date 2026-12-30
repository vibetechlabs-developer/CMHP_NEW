// Real apps.users API. Superuser-only on the backend (IsActiveSuperuser).
// Company memberships and company roles use the same superuser endpoints.
import api from '../../api/axios'

const BASE = '/v1/users/'

// `companyId` scopes the list to that company's own active members only
// (CompanyMembership, not a field on User - the same account can belong
// to more than one company). Omit it to see every account on the
// platform, same as before this was added.
export async function listUsers({ search = '', isActive, companyId } = {}) {
  const params = {}
  if (search) params.search = search
  if (isActive !== undefined) params.is_active = isActive
  if (companyId) params.company_id = companyId
  params.page_size = 100
  const response = await api.get(BASE, { params })
  return response.data.results || []
}

export async function createUser(payload) {
  const response = await api.post(BASE, payload)
  return response.data
}

export async function updateUser(userId, payload) {
  const response = await api.patch(`${BASE}${userId}/`, payload)
  return response.data
}

export async function activateUser(userId) {
  const response = await api.post(`${BASE}${userId}/activate/`)
  return response.data
}

export async function deactivateUser(userId) {
  const response = await api.post(`${BASE}${userId}/deactivate/`)
  return response.data
}

export async function listUserMemberships(userId) {
  const response = await api.get(`${BASE}${userId}/memberships/`)
  return response.data
}

export async function assignUserMembership(userId, companyId) {
  const response = await api.post(`${BASE}${userId}/memberships/`, { company_id: companyId })
  return response.data
}

export async function deactivateUserMembership(userId, membershipId) {
  const response = await api.post(`${BASE}${userId}/memberships/${membershipId}/deactivate/`)
  return response.data
}

export async function listUserRoleAssignments(userId, membershipId) {
  const response = await api.get(`${BASE}${userId}/memberships/${membershipId}/roles/`)
  return response.data
}

export async function assignUserRole(userId, membershipId, roleId) {
  const response = await api.post(`${BASE}${userId}/memberships/${membershipId}/roles/`, { role_id: roleId })
  return response.data
}

export async function deactivateUserRole(userId, membershipId, assignmentId) {
  const response = await api.post(`${BASE}${userId}/memberships/${membershipId}/roles/${assignmentId}/deactivate/`)
  return response.data
}

export async function listMyCompanies() {
  const response = await api.get('/v1/companies/mine/')
  const rows = response.data?.results || response.data || []
  return Array.isArray(rows) ? rows : []
}

export async function listCompanies({ skipForbiddenHandler = false } = {}) {
  const response = await api.get('/v1/companies/', {
    params: { is_active: true, page_size: 100 },
    _skipForbiddenHandler: skipForbiddenHandler,
  })
  return response.data.results || []
}

export async function listCompanyRoles(companyId, { skipForbiddenHandler = false } = {}) {
  const response = await api.get(`/v1/companies/${companyId}/roles/`, {
    params: { is_active: true, page_size: 100 },
    _skipForbiddenHandler: skipForbiddenHandler,
  })
  return response.data.results || response.data || []
}

export async function setUserPassword(userId, newPassword) {
  const response = await api.post(`${BASE}${userId}/set-password/`, { new_password: newPassword })
  return response.data
}

export async function getPageAccessRegistry() {
  const response = await api.get('/v1/page-access/registry/')
  return response.data
}

export async function getUserPageAccess(userId) {
  const response = await api.get(`${BASE}${userId}/page-access/`)
  return response.data
}

export async function updateUserPageAccess(userId, payload) {
  const response = await api.put(`${BASE}${userId}/page-access/`, payload)
  return response.data
}
