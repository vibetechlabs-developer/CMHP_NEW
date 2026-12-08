/* =========================================================
   CMHP ERP - COMPANY-WISE / USER MANAGEMENT PERMISSIONS
   Reads exclusively from backend page-access truth (user.page_access).
   ========================================================= */

function pageLevel(user, pageKey) {
  if (!user || user.is_active === false) return 'none'
  if (user.is_superuser) return 'edit'
  return user?.page_access?.[pageKey] || 'none'
}

function hasView(user, pageKey) {
  const lvl = pageLevel(user, pageKey)
  return lvl === 'view' || lvl === 'edit'
}

function hasEdit(user, pageKey) {
  return pageLevel(user, pageKey) === 'edit'
}

export function isUserActive(user) {
  return Boolean(user && user.is_active !== false)
}

export function canAccessCompany(user, companyId) {
  if (!user) return false
  if (user.is_superuser) return true

  const assigned = Array.isArray(user.profile?.companies)
    ? user.profile.companies.map(Number)
    : []

  if (assigned.includes(Number(companyId))) return true
  return Number(user.profile?.primary_company) === Number(companyId)
}

const MODULE_TO_PAGE = {
  companies: 'user_management',
  departments: 'user_management',
  users: 'user_management',
  inventory: 'inventory_stock',
  operations: 'production',
  orders: 'orders',
  quality: 'quality_assurance',
  invoices: 'invoices',
  hrms: 'hr_dashboard',
  payroll: 'payroll',
  reports: 'hr_reports_audit',
  audit: 'hr_reports_audit',
}

export function checkPermission(user, moduleName, action = 'view') {
  if (!isUserActive(user)) return false
  if (user.is_superuser) return true
  const pageKey = MODULE_TO_PAGE[moduleName]
  if (!pageKey) return false
  if (action === 'view' || action === 'export') {
    return hasView(user, pageKey)
  }
  return hasEdit(user, pageKey)
}

export function canManageCompanies(user) {
  return Boolean(user?.is_superuser)
}

export function canManageAccess(user) {
  return Boolean(user?.is_superuser || hasEdit(user, 'user_management'))
}

export function canManageDepartments(user) {
  return Boolean(user?.is_superuser || hasEdit(user, 'user_management') || hasEdit(user, 'designations'))
}

export function canManageDesignation(user) {
  return Boolean(user?.is_superuser || hasEdit(user, 'designations'))
}

export function canViewCompanies(user) {
  return Boolean(user?.is_superuser || hasView(user, 'user_management'))
}

export function canExportData(user, moduleName) {
  return checkPermission(user, moduleName, 'export')
}
