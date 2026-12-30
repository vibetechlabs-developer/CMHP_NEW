import {
  getActiveCompanyId,
  getUserCompanyIds,
} from '../../utils/workspace'

/* =========================================================
   HRMS PERMISSIONS — Single Source of Truth (UserPageAccess)
   ========================================================= */

function pageLevel(user, pageKey) {
  if (!user || user.is_active === false) return 'none'
  if (user.is_superuser) return 'edit'
  return user?.page_access?.[pageKey] || 'none'
}

export function canViewHrmsPage(user, pageKey) {
  const lvl = pageLevel(user, pageKey)
  return lvl === 'view' || lvl === 'edit'
}

export function canEditHrmsPage(user, pageKey) {
  return pageLevel(user, pageKey) === 'edit'
}

export function canManageEmployees(user) {
  return canEditHrmsPage(user, 'employees')
}

export function canManageAttendance(user) {
  return canEditHrmsPage(user, 'attendance')
}

export function canManageLeave(user) {
  return canEditHrmsPage(user, 'leave')
}

export function canApproveLeave(user) {
  return canEditHrmsPage(user, 'leave')
}

export function canManageMasters(user) {
  return canEditHrmsPage(user, 'holidays_shifts') || canEditHrmsPage(user, 'designations')
}

export function canManagePayroll(user) {
  return canEditHrmsPage(user, 'payroll')
}

export function canViewHrReports(user) {
  return canViewHrmsPage(user, 'hr_reports_audit')
}

export function canViewAllCompanies(user) {
  if (user?.is_superuser) return true
  const companies = user?.profile?.companies
  return Array.isArray(companies) && companies.length > 1
}

export function allowedCompanyIds(user) {
  const activeCompanyId = getActiveCompanyId(user)
  if (activeCompanyId) {
    return [activeCompanyId]
  }
  if (canViewAllCompanies(user)) {
    return []
  }
  return getUserCompanyIds(user)
}
