// Reads exclusively from backend page-access truth (user.page_access).
export function can(userOrRole, capability, pageKey = 'inventory_stock') {
  if (!userOrRole || typeof userOrRole === 'string') return false
  if (userOrRole.is_superuser) return true
  const level = userOrRole?.page_access?.[pageKey] || 'none'
  if (capability === 'view' || capability === 'export') {
    return level === 'view' || level === 'edit'
  }
  return level === 'edit'
}
