export const ROLES = {
  ADMIN: 'ADMIN',
  GENERAL_MANAGER: 'GENERAL_MANAGER',
  STORE_MANAGER: 'STORE_MANAGER',
  QA: 'QA',
  QC: 'QC',
  PRODUCTION: 'PRODUCTION',
  HR: 'HR',
}

export function normalizeRole(userOrRole) {
  const rawRole =
    typeof userOrRole === 'string'
      ? userOrRole
      : (userOrRole?.profile?.role || userOrRole?.role || '')

  return String(rawRole).trim().toUpperCase()
}

export function isSuperAdmin(user) {
  return Boolean(
    user?.is_superuser ||
    normalizeRole(user) === 'ADMIN' ||
    normalizeRole(user) === 'SUPER_ADMIN'
  )
}

export function isManagement(user) {
  const r = normalizeRole(user)
  return r === 'GENERAL_MANAGER' || r === 'MANAGEMENT'
}

export function isHrAdministrator(user) {
  const r = normalizeRole(user)
  return r === 'HR' || r === 'HR_ADMINISTRATOR'
}

export function isHrManager(user) {
  const r = normalizeRole(user)
  return r === 'HR' || r === 'HR_MANAGER'
}

export function isStoresManager(user) {
  const r = normalizeRole(user)
  return r === 'STORE_MANAGER' || r === 'STORES_MANAGER'
}

export function canManageUsers(user) {
  return Boolean(user?.is_superuser || user?.page_access?.user_management === 'edit')
}

export function canManageDepartments(user) {
  return Boolean(
    user?.is_superuser ||
    user?.page_access?.user_management === 'edit' ||
    user?.page_access?.designations === 'edit'
  )
}

export function canManageHr(user) {
  return Boolean(
    user?.is_superuser ||
    user?.page_access?.employees === 'edit' ||
    user?.page_access?.attendance === 'edit' ||
    user?.page_access?.leave === 'edit'
  )
}

export function canManageHrMasters(user) {
  return Boolean(
    user?.is_superuser ||
    user?.page_access?.holidays_shifts === 'edit' ||
    user?.page_access?.designations === 'edit'
  )
}

export function canManagePayroll(user) {
  return Boolean(user?.is_superuser || user?.page_access?.payroll === 'edit')
}
