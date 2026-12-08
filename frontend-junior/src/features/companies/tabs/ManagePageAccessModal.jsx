import { useCallback, useEffect, useMemo, useRef, useState } from 'react'

import Alert from '../../../components/Alert'
import Button from '../../../components/Button'
import Spinner from '../../../components/Spinner'
import { confirmAction } from '../../../components/ConfirmProvider'
import { getErrorMessage } from '../../../utils/errors'
import { notifyError, notifySuccess } from '../../../utils/notifications'
import {
  getPageAccessRegistry,
  getUserPageAccess,
  updateUserPageAccess,
} from '../usersApiService'

import './ManagePageAccessModal.css'

function IndeterminateCheckbox({
  checked,
  indeterminate,
  disabled,
  onChange,
  ariaLabel,
  id,
}) {
  const inputRef = useRef(null)

  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.indeterminate = Boolean(indeterminate) && !checked
    }
  }, [indeterminate, checked])

  return (
    <input
      ref={inputRef}
      id={id}
      type="checkbox"
      className="mpa-checkbox"
      checked={Boolean(checked)}
      disabled={Boolean(disabled)}
      onChange={onChange}
      aria-label={ariaLabel}
    />
  )
}

function getInitials(target) {
  const first = (target?.first_name || '').trim()
  const last = (target?.last_name || '').trim()
  if (first && last) return `${first[0]}${last[0]}`.toUpperCase()
  const fallback = first || target?.full_name || target?.username || 'U'
  return fallback.slice(0, 2).toUpperCase()
}

export default function ManagePageAccessModal({
  user: targetUser,
  onClose,
  onSaved,
}) {
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [collapsed, setCollapsed] = useState({})

  const [registry, setRegistry] = useState(null)
  const [detail, setDetail] = useState(null)
  const [initialPages, setInitialPages] = useState({})
  const [draftPages, setDraftPages] = useState({})
  const [initialStoreId, setInitialStoreId] = useState('')
  const [selectedStoreId, setSelectedStoreId] = useState('')

  useEffect(() => {
    let active = true
    setLoading(true)
    setError('')

    Promise.all([
      getPageAccessRegistry(),
      getUserPageAccess(targetUser.id),
    ])
      .then(([regData, userData]) => {
        if (!active) return
        setRegistry(regData)
        setDetail(userData)
        const basePages = userData?.pages || {}
        setInitialPages(basePages)
        setDraftPages(basePages)
        const existingStore =
          userData?.active_store_ids?.length > 0
            ? String(userData.active_store_ids[0])
            : ''
        setInitialStoreId(existingStore)
        setSelectedStoreId(existingStore)
      })
      .catch((err) => {
        if (!active) return
        setError(getErrorMessage(err))
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [targetUser.id])

  const resolvedUser = detail?.user || targetUser
  const isTargetAdmin = Boolean(
    resolvedUser?.is_superuser || resolvedUser?.role === 'ADMIN'
  )

  const displayName = useMemo(() => {
    const full =
      resolvedUser?.full_name ||
      [resolvedUser?.first_name, resolvedUser?.last_name].filter(Boolean).join(' ')
    return full || resolvedUser?.username || 'User'
  }, [resolvedUser])

  const groups = useMemo(() => registry?.groups || [], [registry])
  const allPages = useMemo(() => registry?.pages || [], [registry])
  const roleDefaults = useMemo(() => {
    if (detail?.role_defaults) return detail.role_defaults
    const roleCode = resolvedUser?.role || ''
    return registry?.role_defaults?.[roleCode] || {}
  }, [detail, registry, resolvedUser])

  const stores = useMemo(
    () => detail?.stores || registry?.stores || [],
    [detail, registry]
  )
  const activeStoreIds = useMemo(
    () => detail?.active_store_ids || [],
    [detail]
  )

  const inventoryPageKeys = useMemo(
    () => allPages.filter((p) => p.group === 'common_inventory').map((p) => p.key),
    [allPages]
  )

  const hasAnyInventoryTicked = useMemo(() => {
    if (isTargetAdmin) return true
    return inventoryPageKeys.some((key) => {
      const level = draftPages[key] || 'none'
      return level === 'view' || level === 'edit'
    })
  }, [isTargetAdmin, inventoryPageKeys, draftPages])

  const needsStoreSelector =
    !isTargetAdmin &&
    hasAnyInventoryTicked &&
    activeStoreIds.length === 0 &&
    stores.length > 1

  const isDirty = useMemo(() => {
    if (isTargetAdmin || loading) return false
    const pagesChanged = allPages.some(
      (page) => (draftPages[page.key] || 'none') !== (initialPages[page.key] || 'none')
    )
    if (pagesChanged) return true
    if (needsStoreSelector && selectedStoreId !== initialStoreId) return true
    return false
  }, [
    isTargetAdmin,
    loading,
    allPages,
    draftPages,
    initialPages,
    needsStoreSelector,
    selectedStoreId,
    initialStoreId,
  ])

  const requestClose = useCallback(async () => {
    if (saving) return
    if (isDirty) {
      const ok = await confirmAction(
        'You have unsaved permission changes. Discard changes and close?',
        {
          title: 'Discard unsaved changes?',
          confirmLabel: 'Discard',
          danger: true,
        }
      )
      if (!ok) return
    }
    onClose()
  }, [saving, isDirty, onClose])

  useEffect(() => {
    const handleKeyDown = (event) => {
      if (event.key === 'Escape') {
        event.preventDefault()
        requestClose()
      }
    }
    document.addEventListener('keydown', handleKeyDown)
    const prevOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      document.removeEventListener('keydown', handleKeyDown)
      document.body.style.overflow = prevOverflow
    }
  }, [requestClose])

  const summary = useMemo(() => {
    let visibleCount = 0
    let editableCount = 0
    for (const page of allPages) {
      const level = isTargetAdmin ? 'edit' : draftPages[page.key] || 'none'
      if (level === 'view' || level === 'edit') visibleCount += 1
      if (level === 'edit') editableCount += 1
    }
    return { visibleCount, editableCount }
  }, [allPages, draftPages, isTargetAdmin])

  const searchTerm = search.trim().toLowerCase()

  const filteredByGroup = useMemo(() => {
    const result = {}
    for (const grp of groups) {
      const grpPages = allPages.filter((p) => p.group === grp.key)
      const visiblePages = grpPages.filter((p) => {
        if (!searchTerm) return true
        const hay = [
          p.label,
          p.display_route,
          p.key,
          ...(Array.isArray(p.routes) ? p.routes : []),
        ]
          .filter(Boolean)
          .join(' ')
          .toLowerCase()
        return hay.includes(searchTerm)
      })
      let sectionVisible = 0
      for (const p of grpPages) {
        const level = isTargetAdmin ? 'edit' : draftPages[p.key] || 'none'
        if (level === 'view' || level === 'edit') sectionVisible += 1
      }
      result[grp.key] = {
        group: grp,
        allGroupPages: grpPages,
        visiblePages,
        sectionVisible,
        totalCount: grpPages.length,
      }
    }
    return result
  }, [groups, allPages, searchTerm, draftPages, isTargetAdmin])

  const toggleSection = (groupKey) => {
    setCollapsed((prev) => ({ ...prev, [groupKey]: !prev[groupKey] }))
  }

  const handleToggleView = (pageKey, checked) => {
    if (isTargetAdmin) return
    setDraftPages((prev) => ({
      ...prev,
      [pageKey]: checked
        ? prev[pageKey] === 'edit'
          ? 'edit'
          : 'view'
        : 'none',
    }))
  }

  const handleToggleEdit = (pageKey, checked) => {
    if (isTargetAdmin) return
    setDraftPages((prev) => ({
      ...prev,
      [pageKey]: checked ? 'edit' : prev[pageKey] === 'none' ? 'none' : 'view',
    }))
  }

  const handleToggleAllView = (pagesInSection, checkAll) => {
    if (isTargetAdmin) return
    setDraftPages((prev) => {
      const next = { ...prev }
      for (const p of pagesInSection) {
        if (checkAll) {
          next[p.key] = next[p.key] === 'edit' ? 'edit' : 'view'
        } else {
          next[p.key] = 'none'
        }
      }
      return next
    })
  }

  const handleToggleAllEdit = (pagesInSection, checkAll) => {
    if (isTargetAdmin) return
    setDraftPages((prev) => {
      const next = { ...prev }
      for (const p of pagesInSection) {
        if (checkAll) {
          next[p.key] = 'edit'
        } else {
          next[p.key] = next[p.key] === 'none' ? 'none' : 'view'
        }
      }
      return next
    })
  }

  const handleSave = async () => {
    if (saving || !isDirty || isTargetAdmin) return
    if (needsStoreSelector && !selectedStoreId) {
      setError('Please select a Shared Store for Common Inventory access.')
      return
    }
    setSaving(true)
    setError('')
    try {
      const payload = { pages: draftPages }
      if (needsStoreSelector && selectedStoreId) {
        payload.store_id = Number(selectedStoreId)
      }
      await updateUserPageAccess(resolvedUser.id, payload)
      notifySuccess(`Permissions updated for ${displayName}`)
      if (onSaved) onSaved(displayName)
      onClose()
    } catch (err) {
      const msg = getErrorMessage(err)
      setError(msg)
      notifyError(msg)
    } finally {
      setSaving(false)
    }
  }

  const anySectionsMatch = groups.some(
    (g) => (filteredByGroup[g.key]?.visiblePages?.length || 0) > 0
  )

  return (
    <div
      className="mpa-backdrop"
      role="dialog"
      aria-modal="true"
      aria-labelledby="mpa-modal-title"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) requestClose()
      }}
    >
      <div className="mpa-modal" onClick={(e) => e.stopPropagation()}>
        <header className="mpa-header">
          <div>
            <h3 id="mpa-modal-title" className="mpa-title">
              Manage Page Access
            </h3>
            <p className="mpa-subtitle">
              Choose which pages this user can see and edit.
            </p>
          </div>
          <button
            type="button"
            className="mpa-close"
            onClick={requestClose}
            aria-label="Close"
            disabled={saving}
          >
            ×
          </button>
        </header>

        <div className="mpa-body">
          {error && (
            <div style={{ marginBottom: 12 }}>
              <Alert type="error">{error}</Alert>
            </div>
          )}

          <div className="mpa-user-card">
            <div className="mpa-user-left">
              <div className="mpa-avatar" aria-hidden="true">
                {getInitials(resolvedUser)}
              </div>
              <div className="mpa-user-meta">
                <div className="mpa-user-name-row">
                  <span className="mpa-user-name">{displayName}</span>
                  <span className={`mpa-role-badge ${isTargetAdmin ? 'admin' : ''}`}>
                    {resolvedUser?.role_label || resolvedUser?.role || 'User'}
                  </span>
                </div>
                <div className="mpa-user-sub">
                  @{resolvedUser?.username}
                  {resolvedUser?.email ? ` · ${resolvedUser.email}` : ''}
                </div>
              </div>
            </div>

            {!loading && registry && (
              <div className="mpa-summary-chips" aria-live="polite">
                <span className="mpa-chip">
                  {summary.visibleCount} {summary.visibleCount === 1 ? 'page' : 'pages'} visible
                  {' · '}
                  {summary.editableCount} editable
                </span>
              </div>
            )}
          </div>

          {isTargetAdmin && (
            <div className="mpa-admin-banner" role="note">
              <span>🛡</span>
              <span>Admin always has full access.</span>
            </div>
          )}

          {loading ? (
            <div style={{ padding: '44px 16px', textAlign: 'center' }}>
              <Spinner tone="brand" label="Loading page permissions..." />
            </div>
          ) : (
            <>
              <div className="mpa-search-row">
                <input
                  type="search"
                  className="mpa-search-input"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search pages..."
                  aria-label="Search pages"
                />
              </div>

              {!anySectionsMatch ? (
                <div className="mpa-empty-search">
                  No pages match &ldquo;{search.trim()}&rdquo;.
                </div>
              ) : (
                <div className="mpa-sections">
                  {groups.map((grp) => {
                    const sec = filteredByGroup[grp.key]
                    if (!sec || sec.visiblePages.length === 0) return null
                    const isOpen = searchTerm ? true : !collapsed[grp.key]

                    const rowsToCount = sec.visiblePages
                    const viewCheckedCount = rowsToCount.filter((p) => {
                      const lvl = isTargetAdmin ? 'edit' : draftPages[p.key] || 'none'
                      return lvl === 'view' || lvl === 'edit'
                    }).length
                    const editCheckedCount = rowsToCount.filter((p) => {
                      const lvl = isTargetAdmin ? 'edit' : draftPages[p.key] || 'none'
                      return lvl === 'edit'
                    }).length

                    const allViewChecked =
                      rowsToCount.length > 0 && viewCheckedCount === rowsToCount.length
                    const someViewChecked =
                      viewCheckedCount > 0 && viewCheckedCount < rowsToCount.length

                    const allEditChecked =
                      rowsToCount.length > 0 && editCheckedCount === rowsToCount.length
                    const someEditChecked =
                      editCheckedCount > 0 && editCheckedCount < rowsToCount.length

                    return (
                      <div key={grp.key} className="mpa-section">
                        <button
                          type="button"
                          className={`mpa-section-header ${isOpen ? 'open' : ''}`}
                          onClick={() => toggleSection(grp.key)}
                          aria-expanded={isOpen}
                        >
                          <span className="mpa-section-title-wrap">
                            <span className="mpa-chevron" aria-hidden="true">
                              {isOpen ? '▼' : '▶'}
                            </span>
                            <span className="mpa-section-title">{grp.label}</span>
                          </span>
                          <span className="mpa-section-count">
                            {sec.sectionVisible}/{sec.totalCount} visible
                          </span>
                        </button>

                        {isOpen && (
                          <>
                            {grp.key === 'common_inventory' && needsStoreSelector && (
                              <div className="mpa-store-box">
                                <label htmlFor="mpa-store-select" className="mpa-store-label">
                                  Assign Shared Store for Inventory Access *
                                </label>
                                <select
                                  id="mpa-store-select"
                                  className="mpa-store-select"
                                  value={selectedStoreId}
                                  onChange={(e) => setSelectedStoreId(e.target.value)}
                                >
                                  <option value="">Select shared store...</option>
                                  {stores.map((s) => (
                                    <option key={s.id} value={String(s.id)}>
                                      {s.name} ({s.code})
                                    </option>
                                  ))}
                                </select>
                              </div>
                            )}

                            <table className="mpa-table">
                              <thead>
                                <tr>
                                  <th>Page</th>
                                  <th className="mpa-col-check">
                                    <label
                                      htmlFor={`mpa-all-view-${grp.key}`}
                                      className="mpa-all-label"
                                    >
                                      <IndeterminateCheckbox
                                        id={`mpa-all-view-${grp.key}`}
                                        checked={allViewChecked}
                                        indeterminate={someViewChecked}
                                        disabled={isTargetAdmin}
                                        ariaLabel={`Toggle all View for ${grp.label}`}
                                        onChange={(e) =>
                                          handleToggleAllView(rowsToCount, e.target.checked)
                                        }
                                      />
                                      <span>View · All</span>
                                    </label>
                                  </th>
                                  <th className="mpa-col-check">
                                    <label
                                      htmlFor={`mpa-all-edit-${grp.key}`}
                                      className="mpa-all-label"
                                    >
                                      <IndeterminateCheckbox
                                        id={`mpa-all-edit-${grp.key}`}
                                        checked={allEditChecked}
                                        indeterminate={someEditChecked}
                                        disabled={isTargetAdmin}
                                        ariaLabel={`Toggle all Edit for ${grp.label}`}
                                        onChange={(e) =>
                                          handleToggleAllEdit(rowsToCount, e.target.checked)
                                        }
                                      />
                                      <span>Edit · All</span>
                                    </label>
                                  </th>
                                </tr>
                              </thead>
                              <tbody>
                                {rowsToCount.map((page) => {
                                  const level = isTargetAdmin
                                    ? 'edit'
                                    : draftPages[page.key] || 'none'
                                  const isView = level === 'view' || level === 'edit'
                                  const isEdit = level === 'edit'
                                  const isHidden = level === 'none'
                                  const defaultLevel = roleDefaults[page.key] || 'none'
                                  const isCustom = !isTargetAdmin && level !== defaultLevel

                                  return (
                                    <tr
                                      key={page.key}
                                      className={isHidden ? 'mpa-row-hidden' : ''}
                                    >
                                      <td>
                                        <div className="mpa-page-head">
                                          <span className="mpa-page-name">{page.label}</span>
                                          {isHidden && (
                                            <span className="mpa-tag-hidden">Hidden</span>
                                          )}
                                          {isCustom && (
                                            <span className="mpa-tag-custom">Custom</span>
                                          )}
                                        </div>
                                        <div className="mpa-page-route">
                                          {page.display_route || page.routes?.[0] || ''}
                                        </div>
                                        {page.helper_text && (
                                          <div className="mpa-helper">{page.helper_text}</div>
                                        )}
                                      </td>

                                      <td className="mpa-col-check">
                                        <label
                                          htmlFor={`mpa-view-${page.key}`}
                                          className={`mpa-check-label ${isTargetAdmin ? 'disabled' : ''}`}
                                          title={`View ${page.label}`}
                                        >
                                          <input
                                            id={`mpa-view-${page.key}`}
                                            type="checkbox"
                                            className="mpa-checkbox"
                                            checked={isView}
                                            disabled={isTargetAdmin}
                                            aria-label={`View ${page.label}`}
                                            onChange={(e) =>
                                              handleToggleView(page.key, e.target.checked)
                                            }
                                          />
                                        </label>
                                      </td>

                                      <td className="mpa-col-check">
                                        <label
                                          htmlFor={`mpa-edit-${page.key}`}
                                          className={`mpa-check-label ${isTargetAdmin ? 'disabled' : ''}`}
                                          title={`Edit ${page.label}`}
                                        >
                                          <input
                                            id={`mpa-edit-${page.key}`}
                                            type="checkbox"
                                            className="mpa-checkbox"
                                            checked={isEdit}
                                            disabled={isTargetAdmin}
                                            aria-label={`Edit ${page.label}`}
                                            onChange={(e) =>
                                              handleToggleEdit(page.key, e.target.checked)
                                            }
                                          />
                                        </label>
                                      </td>
                                    </tr>
                                  )
                                })}
                              </tbody>
                            </table>
                          </>
                        )}
                      </div>
                    )
                  })}
                </div>
              )}
            </>
          )}
        </div>

        <footer className="mpa-footer">
          <span className="mpa-footer-note">
            Changes apply when the user refreshes or logs in again.
          </span>
          <div className="mpa-footer-actions">
            <Button variant="secondary" onClick={requestClose} disabled={saving}>
              Cancel
            </Button>
            {!isTargetAdmin && (
              <Button
                onClick={handleSave}
                loading={saving}
                loadingText="Saving..."
                disabled={loading || !isDirty || saving}
              >
                Save Changes
              </Button>
            )}
          </div>
        </footer>
      </div>
    </div>
  )
}
