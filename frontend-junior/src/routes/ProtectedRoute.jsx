import {
  Navigate,
  Outlet,
  useLocation,
} from 'react-router-dom'

import useAuth from '../hooks/useAuth'
import { usePageAccess } from '../hooks/usePageAccess'

import {
  getCurrentWorkspace,
  hasCommonInventoryAccess,
  requiresWorkspaceSelection,
  WORKSPACES,
} from '../utils/workspace'

/*
 * Page-level permission guard.
 * Reads live page access from PageAccessContext (single source of truth).
 * Redirects unauthorized users cleanly to /dashboard (never shows Access Restricted).
 */
export function PageRoute({
  pageKey = null,
  pageKeys = [],
  children,
}) {
  const { loaded, canAnyView } = usePageAccess()
  const location = useLocation()

  if (!loaded) {
    return null
  }

  const keys = Array.isArray(pageKeys) && pageKeys.length > 0
    ? pageKeys
    : (pageKey ? [pageKey] : [])

  if (keys.length > 0 && !canAnyView(...keys)) {
    return (
      <Navigate
        to="/dashboard"
        state={{ from: location }}
        replace
      />
    )
  }

  return children
}

// Keep RoleRoute export as thin backwards-compatible alias if imported anywhere
export const RoleRoute = PageRoute

export default function ProtectedRoute() {
  const {
    isAuthenticated,
    user,
  } = useAuth()

  const { loaded, hasInventoryAccess } = usePageAccess()

  const location = useLocation()

  if (!isAuthenticated) {
    return (
      <Navigate
        to="/login"
        state={{ from: location }}
        replace
      />
    )
  }

  if (location.pathname === '/workspace-select') {
    return <Outlet />
  }

  if (location.pathname.replace(/\/$/, '') === '/organization-setup') {
    return <Outlet />
  }

  const workspace = getCurrentWorkspace(user)

  if (requiresWorkspaceSelection(user) && !workspace) {
    return (
      <Navigate
        to="/workspace-select"
        replace
      />
    )
  }

  if (location.pathname === '/profile') {
    return <Outlet />
  }

  const allowCommon = Boolean(hasInventoryAccess || hasCommonInventoryAccess(user))

  /*
   * Common Inventory workspace isolation:
   * - Can only access /inventory/* when user actually has inventory access.
   * - If inventory access was revoked while in COMMON, fall back to /dashboard.
   */
  if (workspace === WORKSPACES.COMMON) {
    if (loaded && !allowCommon) {
      if (location.pathname.startsWith('/inventory')) {
        return <Navigate to="/dashboard" replace />
      }
      return <Outlet />
    }
    if (!location.pathname.startsWith('/inventory')) {
      return <Navigate to="/inventory" replace />
    }
  }

  /*
   * Company workspaces cannot access Common Inventory routes.
   */
  if (
    workspace === WORKSPACES.COMPANY_A ||
    workspace === WORKSPACES.COMPANY_B
  ) {
    if (location.pathname.startsWith('/inventory')) {
      return <Navigate to="/dashboard" replace />
    }
  }

  return <Outlet />
}
