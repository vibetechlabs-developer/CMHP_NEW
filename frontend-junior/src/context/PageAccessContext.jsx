import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'
import api from '../api/axios'
import useAuth from '../hooks/useAuth'
import { storage } from '../utils/storage'

export const PageAccessContext = createContext(null)

const INVENTORY_PAGE_KEYS = [
  'inventory_stock',
  'materials_suppliers',
  'purchasing',
  'issue_return',
  'batch_planning',
  'control_samples',
]

const EMPTY_STATE = {
  is_superuser: false,
  role: '',
  role_label: 'User',
  pages: {},
  has_inventory_access: false,
}

function buildStateFromUser(user) {
  if (!user) return EMPTY_STATE
  const pages = user.page_access || {}
  const isSuper = Boolean(user.is_superuser || user?.profile?.role === 'ADMIN' || user?.profile?.role === 'SUPER_ADMIN')
  const hasInv = Boolean(
    isSuper ||
    user?.profile?.can_access_common_inventory ||
    INVENTORY_PAGE_KEYS.some((k) => pages[k] === 'view' || pages[k] === 'edit')
  )
  return {
    is_superuser: isSuper,
    role: user?.profile?.role || '',
    role_label: user?.profile?.role_label || 'User',
    pages,
    has_inventory_access: hasInv,
  }
}

export function PageAccessProvider({ children }) {
  const { user, token, isAuthenticated, updateCurrentUser } = useAuth()
  const [state, setState] = useState(() => buildStateFromUser(user))
  const [loaded, setLoaded] = useState(() => !isAuthenticated || Boolean(user?.page_access))
  const [loading, setLoading] = useState(false)
  const lastFetchedAtRef = useRef(0)
  const userRef = useRef(user)
  userRef.current = user

  // Sync immediately when user changes (e.g. fresh login payload already carries page_access)
  useEffect(() => {
    if (!isAuthenticated || !token) {
      setState(EMPTY_STATE)
      setLoaded(true)
      return
    }
    if (user?.page_access) {
      setState(buildStateFromUser(user))
      setLoaded(true)
    }
  }, [isAuthenticated, token, user])

  const refreshPageAccess = useCallback(
    async ({ force = false } = {}) => {
      if (!storage.getToken()) return null
      const now = Date.now()
      if (!force && now - lastFetchedAtRef.current < 800) {
        return null
      }
      lastFetchedAtRef.current = now
      setLoading(true)
      try {
        const res = await api.get('/v1/me/page-access/')
        const data = res.data || {}
        const nextState = {
          is_superuser: Boolean(data.is_superuser),
          role: data.role || (data.is_superuser ? 'ADMIN' : ''),
          role_label: data.role_label || (data.is_superuser ? 'Admin' : 'User'),
          pages: data.pages || {},
          has_inventory_access: Boolean(data.has_inventory_access),
        }
        setState(nextState)
        setLoaded(true)

        const curUser = userRef.current || storage.getUser()
        if (curUser) {
          const updatedUser = {
            ...curUser,
            is_superuser: nextState.is_superuser,
            page_access: nextState.pages,
            profile: {
              ...(curUser.profile || {}),
              role: nextState.role || curUser.profile?.role || '',
              role_label: nextState.role_label || curUser.profile?.role_label || 'User',
              can_access_common_inventory: nextState.has_inventory_access,
            },
          }
          storage.setUser(updatedUser)
          if (typeof updateCurrentUser === 'function') {
            updateCurrentUser(updatedUser)
          }
        }
        return nextState
      } catch {
        setLoaded(true)
        return null
      } finally {
        setLoading(false)
      }
    },
    [updateCurrentUser]
  )

  // Fetch right after login / token restore
  useEffect(() => {
    if (isAuthenticated && token) {
      refreshPageAccess({ force: true })
    }
  }, [isAuthenticated, token, refreshPageAccess])

  // Refresh on window focus and after any 403 error
  useEffect(() => {
    if (!isAuthenticated || !token) return undefined
    const handleFocus = () => {
      refreshPageAccess()
    }
    const handleForbidden = () => {
      refreshPageAccess({ force: true })
    }
    window.addEventListener('focus', handleFocus)
    window.addEventListener('cmhp:forbidden', handleForbidden)
    return () => {
      window.removeEventListener('focus', handleFocus)
      window.removeEventListener('cmhp:forbidden', handleForbidden)
    }
  }, [isAuthenticated, token, refreshPageAccess])

  const canView = useCallback(
    (pageKey) => {
      if (state.is_superuser) return true
      const level = state.pages?.[pageKey]
      return level === 'view' || level === 'edit'
    },
    [state.is_superuser, state.pages]
  )

  const canEdit = useCallback(
    (pageKey) => {
      if (state.is_superuser) return true
      return state.pages?.[pageKey] === 'edit'
    },
    [state.is_superuser, state.pages]
  )

  const canAnyView = useCallback(
    (...keys) => keys.some((k) => canView(k)),
    [canView]
  )

  const canAnyEdit = useCallback(
    (...keys) => keys.some((k) => canEdit(k)),
    [canEdit]
  )

  const value = useMemo(
    () => ({
      isSuperuser: state.is_superuser,
      role: state.role,
      roleLabel: state.role_label,
      pages: state.pages,
      hasInventoryAccess: state.has_inventory_access,
      loaded,
      loading,
      canView,
      canEdit,
      canAnyView,
      canAnyEdit,
      refreshPageAccess,
    }),
    [state, loaded, loading, canView, canEdit, canAnyView, canAnyEdit, refreshPageAccess]
  )

  return <PageAccessContext.Provider value={value}>{children}</PageAccessContext.Provider>
}

export function usePageAccessFallback() {
  const user = storage.getUser()
  if (!user) {
    return {
      isSuperuser: false,
      role: '',
      roleLabel: 'User',
      pages: {},
      hasInventoryAccess: false,
      loaded: true,
      loading: false,
      canView: () => true,
      canEdit: () => true,
      canAnyView: () => true,
      canAnyEdit: () => true,
      refreshPageAccess: async () => null,
    }
  }
  const state = buildStateFromUser(user)
  return {
    isSuperuser: state.is_superuser,
    role: state.role,
    roleLabel: state.role_label,
    pages: state.pages,
    hasInventoryAccess: state.has_inventory_access,
    loaded: true,
    loading: false,
    canView: (pageKey) => {
      if (state.is_superuser) return true
      const level = state.pages?.[pageKey]
      return level === 'view' || level === 'edit'
    },
    canEdit: (pageKey) => {
      if (state.is_superuser) return true
      return state.pages?.[pageKey] === 'edit'
    },
    canAnyView: (...keys) => keys.some((k) => state.is_superuser || state.pages?.[k] === 'view' || state.pages?.[k] === 'edit'),
    canAnyEdit: (...keys) => keys.some((k) => state.is_superuser || state.pages?.[k] === 'edit'),
    refreshPageAccess: async () => null,
  }
}

export function usePageAccess() {
  const ctx = useContext(PageAccessContext)
  return ctx || usePageAccessFallback()
}
