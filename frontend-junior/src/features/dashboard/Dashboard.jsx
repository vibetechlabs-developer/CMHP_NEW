import { useEffect, useMemo, useState } from 'react'
import { useSelector } from 'react-redux'
import { Link, useNavigate } from 'react-router-dom'
import useAuth from '../../hooks/useAuth'
import { usePageAccess } from '../../hooks/usePageAccess'
import useWorkspace from '../../hooks/useWorkspace'

import {
  Sparkline,
  DonutChart,
  AreaTrendChart,
  GroupedBarChart,
} from './charts'

import {
  selectActiveCompanyId,
  selectActiveCompanyKey,
} from '../../utils/companySelectors'
import { getSalesOrderSummary, listSalesOrders } from '../operations/salesOrdersService'
import { listProducts } from '../products/productsService'
import { listUsers } from '../companies/usersApiService'
import { getMyStores, getStoreSummary } from '../store/storeService'
import { listPurchaseOrders } from '../inventory/purchasingService'
import { hrService } from '../hrms/hrService'
import { currentMonth } from '../hrms/hrUtils'
import api from '../../api/axios'
import { getErrorMessage } from '../../utils/errors'

import './Dashboard.css'
import '../inventory/tabs/CommonInventory.css'

/* =========================================================
   DATE RANGE HELPERS
   ========================================================= */

function isWithinRange(dateStr, rangeType, customStart, customEnd) {
  if (!dateStr) return true
  if (rangeType === 'ALL') return true
  const itemDate = new Date(dateStr)
  const now = new Date()

  if (rangeType === 'TODAY') {
    return (
      itemDate.getFullYear() === now.getFullYear() &&
      itemDate.getMonth() === now.getMonth() &&
      itemDate.getDate() === now.getDate()
    )
  }

  if (rangeType === 'THIS_WEEK') {
    const oneWeekAgo = new Date(now.getTime() - 7 * 86400000)
    return itemDate >= oneWeekAgo && itemDate <= now
  }

  if (rangeType === 'THIS_MONTH') {
    return (
      itemDate.getFullYear() === now.getFullYear() &&
      itemDate.getMonth() === now.getMonth()
    )
  }

  if (rangeType === 'THIS_YEAR') {
    return itemDate.getFullYear() === now.getFullYear()
  }

  if (rangeType === 'CUSTOM') {
    const dateFormatted = dateStr.slice(0, 10)
    if (customStart && dateFormatted < customStart) return false
    if (customEnd && dateFormatted > customEnd) return false
    return true
  }

  return true
}

function orderDateBounds(range, from, to) {
  const now = new Date()
  const localDate = (date) => (
    `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
  )
  const today = localDate(now)
  switch (range) {
    case 'TODAY': return { from: today, to: today }
    case 'THIS_WEEK': {
      const start = new Date(now)
      start.setDate(start.getDate() - 7)
      return { from: localDate(start), to: today }
    }
    case 'THIS_MONTH':
      return { from: localDate(new Date(now.getFullYear(), now.getMonth(), 1)), to: localDate(new Date(now.getFullYear(), now.getMonth() + 1, 0)) }
    case 'THIS_YEAR': return { from: `${now.getFullYear()}-01-01`, to: `${now.getFullYear()}-12-31` }
    case 'CUSTOM': return { from, to }
    default: return {}
  }
}

function getTimeBasedGreeting(hour) {
  if (hour >= 5 && hour < 12) return 'Good Morning'
  if (hour >= 12 && hour < 17) return 'Good Afternoon'
  if (hour >= 17 && hour < 21) return 'Good Evening'
  return 'Good Night'
}

function getDeadlineBadge(deadline, status) {
  if (!deadline) return { label: 'No Deadline', className: 'dash-deadline-normal' }
  const st = String(status || '').toUpperCase()
  if (['DELIVERED', 'COMPLETED', 'CANCELLED'].includes(st)) {
    return { label: 'Completed', className: 'dash-deadline-normal' }
  }

  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const dead = new Date(`${deadline}T00:00:00`)
  const diffDays = Math.round((dead - today) / (1000 * 60 * 60 * 24))

  if (diffDays < 0) {
    return { label: `Overdue by ${Math.abs(diffDays)}d`, className: 'dash-deadline-overdue' }
  }
  if (diffDays === 0) {
    return { label: 'Due Today', className: 'dash-deadline-due-soon' }
  }
  if (diffDays <= 7) {
    return { label: `${diffDays} days left`, className: 'dash-deadline-due-soon' }
  }
  return { label: `${diffDays} days left`, className: 'dash-deadline-normal' }
}

function formatRelativeTime(timestamp) {
  if (!timestamp) return 'Just now'
  const seconds = Math.max(0, (Date.now() - new Date(timestamp).getTime()) / 1000)
  if (seconds < 60) return 'Just now'
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`
  return `${Math.floor(seconds / 86400)}d ago`
}

/* =========================================================
   MAIN COMPANY DASHBOARD COMPONENT
   ========================================================= */

export default function Dashboard() {
  const { user } = useAuth()
  const { activeWorkspace } = useWorkspace()
  const navigate = useNavigate()

  // Redux state
  const erpState = useSelector((state) => state.erp || {})
  const activeCompIdFromSelector = useSelector(selectActiveCompanyId)
  const activeCompKeyFromSelector = useSelector(selectActiveCompanyKey)

  const realCompanies = user?.profile?.real_companies || []
  // Determine active company target with real backend company mapping
  const targetCompanyId = useMemo(() => {
    if (activeWorkspace?.id === 'company_b') {
      return realCompanies[1]?.id || 3
    }
    if (activeWorkspace?.id === 'company_a') {
      return realCompanies[0]?.id || 2
    }
    if (activeWorkspace?.companyId) {
      const raw = Number(activeWorkspace.companyId)
      // Slot 1 is first real company (CMHP, id: 2)
      if (raw === 1) return realCompanies[0]?.id || 2
      // Slot 2 is second real company (Tej Biocare, id: 3)
      if (raw === 2 && realCompanies.length > 1 && realCompanies[0]?.id === 2) {
        return realCompanies[1]?.id || 3
      }
      return raw
    }
    return Number(activeCompIdFromSelector) || realCompanies[0]?.id || 2
  }, [activeWorkspace, realCompanies, activeCompIdFromSelector])

  const companyName = useMemo(() => {
    const found = realCompanies.find((c) => c.id === targetCompanyId)
    if (found?.display_name || found?.name) return found.display_name || found.name
    return targetCompanyId === 3 ? 'Tej Biocare' : 'CMHP Pharma'
  }, [realCompanies, targetCompanyId])

  const isCompanyB = targetCompanyId === 3 || activeWorkspace?.id === 'company_b'

  const { canView, hasInventoryAccess, loaded: pageAccessLoaded } = usePageAccess()
  const role = String(user?.profile?.role || user?.role || '').toUpperCase()
  const canViewOrders = canView('orders')
  const canViewProducts = canView('products')
  const canViewInvoices = canView('invoices')
  const canViewHrDash = canView('hr_dashboard')
  const canViewEmployees = canView('employees')
  const canViewAttendance = canView('attendance')
  const canViewLeave = canView('leave')
  const canViewHolidaysShifts = canView('holidays_shifts')
  const canViewAudit = canView('hr_reports_audit')
  const canViewUsers = canView('user_management')
  const canViewSelfService = canView('self_service')
  const hasOperationalOverview = Boolean(
    canViewOrders || canViewProducts || canViewInvoices || canViewHrDash || canViewEmployees
  )

  // Time & Greeting
  const [currentHour] = useState(() => new Date().getHours())
  const greeting = getTimeBasedGreeting(currentHour)
  const displayName = user?.first_name || user?.username || 'Admin'

  const formattedToday = useMemo(() => {
    return new Date().toLocaleDateString('en-IN', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    })
  }, [])

  // Date range filter: 'ALL' | 'TODAY' | 'THIS_WEEK' | 'THIS_MONTH' | 'THIS_YEAR' | 'CUSTOM'
  const [dateRange, setDateRange] = useState('ALL')
  const [customStart, setCustomStart] = useState('')
  const [customEnd, setCustomEnd] = useState('')

  // Live Backend Data
  const [orderData, setOrderData] = useState(null)
  const [productData, setProductData] = useState(null)
  const [orderSummaryData, setOrderSummary] = useState(null)
  const [invoiceData, setInvoiceData] = useState(null)
  const [realUsers, setRealUsers] = useState(null)
  const [realStoreSummary, setRealStoreSummary] = useState(null)
  const [purchaseOrderCount, setPurchaseOrderCount] = useState(null)
  // Live HRMS summary: { kpis: { totalEmployees, presentToday, onLeaveToday, ... }, ... }
  const [realHrmsSummary, setRealHrmsSummary] = useState(null)
  const [realHrmsAuditLogs, setRealHrmsAuditLogs] = useState([])
  const [mySelfSummary, setMySelfSummary] = useState({
    profile: null,
    todayAttendance: null,
    balances: [],
    structure: null,
  })
  const [loadingData, setLoadingData] = useState(false)

  useEffect(() => {
    if (!targetCompanyId || !pageAccessLoaded) return
    let active = true
    setLoadingData(true)
    setPurchaseOrderCount(null)
    setRealStoreSummary(null)

    const tasks = []

    if (canViewSelfService || canViewAttendance || canViewLeave || canViewHolidaysShifts) {
      tasks.push(
        Promise.all([
          hrService.getMyProfile().catch(() => ({ data: null })),
          canViewAttendance ? hrService.getMyTodayAttendance(user?.id).catch(() => ({ data: null })) : Promise.resolve({ data: null }),
          canViewLeave ? hrService.getLeaveBalances(user?.id).catch(() => ({ data: [] })) : Promise.resolve({ data: [] }),
          canViewSelfService ? hrService.getSalaryStructures(null, user?.id).catch(() => ({ data: [] })) : Promise.resolve({ data: [] }),
        ]).then(([profRes, attRes, balRes, structRes]) => {
          const structs = Array.isArray(structRes?.data) ? structRes.data : []
          const balRaw = balRes?.data?.balances ?? balRes?.data
          setMySelfSummary({
            profile: profRes?.data || null,
            todayAttendance: attRes?.data || null,
            balances: Array.isArray(balRaw) ? balRaw : [],
            structure: structs[0] || null,
          })
        })
      )
    }

    if (canViewOrders) {
      tasks.push(
        listSalesOrders(targetCompanyId, { pageSize: 100 })
          .then((data) => { if (active) setOrderData({ companyId: targetCompanyId, ...data }) })
          .catch(() => { if (active) setOrderData(null) })
      )
    }

    if (canViewProducts) {
      tasks.push(
        listProducts(targetCompanyId, { pageSize: 5 })
          .then((data) => { if (active) setProductData({ companyId: targetCompanyId, ...data }) })
          .catch(() => { if (active) setProductData(null) })
      )
    }

    if (canView('purchasing')) {
      tasks.push(
        listPurchaseOrders(targetCompanyId, { pageSize: 1 })
          .then((res) => { if (active) setPurchaseOrderCount(res.count) })
          .catch(() => { if (active) setPurchaseOrderCount(null) })
      )
    }

    if (canViewUsers) {
      tasks.push(
        listUsers({ companyId: targetCompanyId })
          .then((users) => setRealUsers(users || []))
          .catch(() => setRealUsers(null))
      )
    }

    if (hasInventoryAccess) {
      tasks.push(
        getMyStores()
          .then(async (stores) => {
            if (stores && stores.length > 0) {
              const sum = await getStoreSummary(stores[0].id)
              if (active) setRealStoreSummary(sum)
            }
          })
          .catch(() => {})
      )
    }

    if (canViewHrDash) {
      tasks.push(
        api.get(`/v1/companies/${targetCompanyId}/hrms/dashboard/summary/`)
          .then((res) => setRealHrmsSummary(res.data))
          .catch(() => setRealHrmsSummary(null))
      )
    }

    if (canViewAudit) {
      tasks.push(
        hrService.getAuditLogs()
          .then((res) => setRealHrmsAuditLogs(Array.isArray(res?.data) ? res.data : []))
          .catch(() => setRealHrmsAuditLogs([]))
      )
    }

    Promise.allSettled(tasks).finally(() => { if (active) setLoadingData(false) })
    return () => { active = false }
  }, [
    targetCompanyId,
    pageAccessLoaded,
    user?.id,
    canViewOrders,
    canViewProducts,
    canViewUsers,
    canViewHrDash,
    canViewAudit,
    canViewAttendance,
    canViewLeave,
    canViewHolidaysShifts,
    canViewSelfService,
    hasInventoryAccess,
    canView,
  ])

  useEffect(() => {
    setOrderSummary(null)
    if (!targetCompanyId || !canViewOrders) return
    const bounds = orderDateBounds(dateRange, customStart, customEnd)
    if (bounds.from && bounds.to && bounds.from > bounds.to) return

    let active = true
    getSalesOrderSummary(targetCompanyId, bounds)
      .then((summary) => { if (active) setOrderSummary({ companyId: targetCompanyId, summary }) })
      .catch(() => { if (active) setOrderSummary(null) })
    return () => { active = false }
  }, [targetCompanyId, canViewOrders, dateRange, customStart, customEnd])

  useEffect(() => {
    if (!targetCompanyId || !canViewInvoices) return
    const controller = new AbortController()
    api.get(`/v1/companies/${targetCompanyId}/invoice-history/`, { signal: controller.signal })
      .then(({ data }) => {
        if (!controller.signal.aborted && Array.isArray(data?.results)) {
          setInvoiceData({ companyId: targetCompanyId, rows: data.results })
        }
      })
      .catch(() => { if (!controller.signal.aborted) setInvoiceData(null) })
    return () => controller.abort()
  }, [targetCompanyId, canViewInvoices])

  /* =========================================================
     COMPANY DATA EXTRACTION (Strict Company Separation)
     ========================================================= */

  const companyProducts = useMemo(
    () => canViewProducts && productData?.companyId === targetCompanyId ? productData.results || [] : [],
    [canViewProducts, productData, targetCompanyId],
  )
  const totalProducts = canViewProducts && productData?.companyId === targetCompanyId
    ? productData.count
    : null

  const companyOrders = useMemo(
    () => canViewOrders && orderData?.companyId === targetCompanyId ? orderData.results || [] : [],
    [canViewOrders, orderData, targetCompanyId],
  )

  const companyInvoices = canViewInvoices && invoiceData?.companyId === targetCompanyId ? invoiceData.rows : null

  const totalInvoiced = useMemo(() => {
    if (!companyInvoices) return null
    const { from, to } = orderDateBounds(dateRange, customStart, customEnd)
    return companyInvoices.reduce((total, invoice) => {
      if (!invoice.has_sheet || !invoice.number || (invoice.status && invoice.status !== 'COMPLETED')) return total
      const date = String(invoice.date || '').replace(/^(\d{2})[.\/-](\d{2})[.\/-](\d{4})$/, '$3-$2-$1').slice(0, 10)
      if ((from && date < from) || (to && date > to)) return total
      const value = Number(invoice.total)
      return Number.isFinite(value) ? total + Math.round(value * 100) : total
    }, 0) / 100
  }, [companyInvoices, dateRange, customStart, customEnd])

  const companyEmployees = useMemo(() => {
    return Array.isArray(realUsers) ? realUsers : []
  }, [realUsers])

  const companyAuditLogs = useMemo(() => {
    if (realStoreSummary?.recent_activity_items && realStoreSummary.recent_activity_items.length > 0) {
      return realStoreSummary.recent_activity_items.slice(0, 6).map((item) => ({
        id: item.id,
        action: item.movement_label || item.movement_type,
        description: `${item.material_name} (${item.quantity} ${item.unit_code}) · Ref: ${item.reference || item.batch_lot || 'N/A'}`,
        timestamp: item.posted_at,
      }))
    }
    return (realHrmsAuditLogs || []).slice(0, 6)
  }, [realStoreSummary, realHrmsAuditLogs])

  /* =========================================================
     DATE-FILTERED DATA & METRICS
     ========================================================= */

  const filteredOrders = useMemo(() => {
    return companyOrders.filter((o) =>
      isWithinRange(o.order_date || o.created_at, dateRange, customStart, customEnd)
    )
  }, [companyOrders, dateRange, customStart, customEnd])

  const orderSummary = canViewOrders && orderSummaryData?.companyId === targetCompanyId
    ? orderSummaryData.summary
    : null

  // KPI Metrics
  const kpiData = useMemo(() => {
    const totalOrders = orderSummary?.total ?? null
    const pendingOrders = orderSummary?.pending ?? null
    const overdueOrders = orderSummary?.overdue ?? null
    const stockFeature = realStoreSummary?.features?.low_stock
    const lowStockProducts = stockFeature?.configured
      ? stockFeature.low_stock_count
      : (realStoreSummary?.low_stock ?? realStoreSummary?.low_stock_items?.length ?? null)
    const totalRevenue = orderSummary ? Number(orderSummary.order_value) : null
    const confirmedValue = orderSummary ? Number(orderSummary.confirmed_value) : null
    const draftValue = orderSummary ? totalRevenue - confirmedValue : null

    // Staff / HRMS — live PostgreSQL counts from HRMS Dashboard Summary API
    const totalEmployees = realHrmsSummary?.kpis?.totalEmployees ?? companyEmployees.length
    const presentToday = realHrmsSummary?.kpis?.presentToday ?? 0

    return {
      totalOrders,
      pendingOrders,
      overdueOrders,
      totalProducts,
      lowStockProducts,
      confirmedValue,
      draftValue,
      totalEmployees,
      presentToday,
      totalPurchaseOrders: purchaseOrderCount,
    }
  }, [
    orderSummary,
    totalProducts,
    realStoreSummary,
    companyEmployees,
    purchaseOrderCount,
    realHrmsSummary,
  ])

  /* =========================================================
     CHARTS DATA PREPARATION
     ========================================================= */

  // 1. Orders Trend Chart (Over 7 time slots or days)
  const ordersTrendData = useMemo(() => {
    const daysMap = new Map()
    const now = new Date()

    // Last 7 days
    for (let i = 6; i >= 0; i--) {
      const d = new Date(now.getTime() - i * 86400000)
      const key = d.toISOString().slice(0, 10)
      const label = d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })
      daysMap.set(key, { label, value: 0 })
    }

    filteredOrders.forEach((o) => {
      const d = (o.order_date || o.created_at || '').slice(0, 10)
      if (daysMap.has(d)) {
        daysMap.get(d).value += 1
      }
    })

    const result = Array.from(daysMap.values())
    if (result.every((r) => r.value === 0)) {
      // Clean fallback curve if no orders in specific 7 days
      return [
        { label: 'Day 1', value: 0 },
        { label: 'Day 2', value: 0 },
        { label: 'Day 3', value: 0 },
        { label: 'Day 4', value: 0 },
        { label: 'Day 5', value: 0 },
        { label: 'Day 6', value: 0 },
        { label: 'Day 7', value: 0 },
      ]
    }
    return result
  }, [filteredOrders])

  // 2. Orders by Status Donut
  const ordersStatusData = useMemo(() => {
    const counts = {
      CONFIRMED: 0,
      IN_PRODUCTION: 0,
      QC_PENDING: 0,
      DISPATCHED: 0,
      DELIVERED: 0,
      DRAFT: 0,
    }

    filteredOrders.forEach((o) => {
      const st = String(o.status || 'DRAFT').toUpperCase()
      if (counts[st] !== undefined) counts[st]++
      else counts.DRAFT++
    })

    const colors = {
      CONFIRMED: '#0284c7',
      IN_PRODUCTION: '#eab308',
      QC_PENDING: '#8b5cf6',
      DISPATCHED: '#ec4899',
      DELIVERED: '#16a34a',
      DRAFT: '#94a3b8',
    }

    return Object.entries(counts)
      .filter(([, val]) => val > 0)
      .map(([st, val]) => ({
        label: st.replace('_', ' '),
        value: val,
        color: colors[st] || '#64748b',
      }))
  }, [filteredOrders])

  // 3. Revenue vs Collected Monthly Comparison
  const revenueComparisonData = useMemo(() => {
    const now = new Date()
    const months = []
    for (let i = 5; i >= 0; i--) {
      const d = new Date(now.getFullYear(), now.getMonth() - i, 1)
      const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
      const label = d.toLocaleDateString('en-IN', { month: 'short' })
      months.push({ key, label, revenue: 0, collected: 0 })
    }

    const monthMap = new Map(months.map((m) => [m.key, m]))

    companyOrders.forEach((o) => {
      if (o.currency !== 'INR') return
      const dateStr = o.order_date || o.created_at || ''
      const key = dateStr.slice(0, 7)
      if (monthMap.has(key)) {
        const item = monthMap.get(key)
        const val = Number(o.subtotal || 0) || (o.lines || []).reduce(
          (sum, l) => sum + (Number(l.line_amount) || Number(l.quantity) * Number(l.unit_price) || 0),
          0,
        )
        item.revenue += val
        const st = String(o.status || 'DRAFT').toUpperCase()
        if (st === 'CONFIRMED') {
          item.collected += val
        }
      }
    })

    return months.map(({ label, revenue, collected }) => ({
      label,
      revenue,
      collected,
    }))
  }, [companyOrders])

  // 4. Upcoming Order Deadlines (Nearest first)
  const upcomingDeadlines = useMemo(() => {
    return [...companyOrders]
      .filter((o) => o.requested_delivery_date || o.delivery_deadline || o.delivery_date)
      .sort((a, b) => {
        const da = a.requested_delivery_date || a.delivery_deadline || a.delivery_date || '9999'
        const db = b.requested_delivery_date || b.delivery_deadline || b.delivery_date || '9999'
        return da.localeCompare(db)
      })
      .slice(0, 5)
  }, [companyOrders])

  // 5. Recent Orders (Latest 5)
  const recentOrders = useMemo(() => {
    return [...companyOrders]
      .sort((a, b) => (b.order_date || b.created_at || '').localeCompare(a.order_date || a.created_at || ''))
      .slice(0, 5)
  }, [companyOrders])

  // 6. Low Stock Products & Materials
  const lowStockAlerts = useMemo(() => {
    if (realStoreSummary?.low_stock_items && realStoreSummary.low_stock_items.length > 0) {
      return realStoreSummary.low_stock_items.slice(0, 5).map((item) => ({
        id: item.material_id,
        code: item.material_code,
        name: item.material_name,
        current_stock: item.current_quantity,
        reorder_level: item.reorder_level,
        uom: item.unit_code,
        isMaterial: true,
      }))
    }
    return []
  }, [realStoreSummary])

  // 7. HR Snapshot
  const hrSnapshot = useMemo(() => {
    const onLeaveToday = realHrmsSummary?.kpis?.onLeaveToday ?? 0

    const upcomingHolidays =
      Array.isArray(realHrmsSummary?.upcomingHolidays) && realHrmsSummary.upcomingHolidays.length > 0
        ? realHrmsSummary.upcomingHolidays.slice(0, 2)
        : []

    return {
      totalEmployees: kpiData.totalEmployees,
      presentToday: kpiData.presentToday,
      onLeaveToday,
      upcomingHolidays,
    }
  }, [realHrmsSummary, kpiData])

  /* =========================================================
     MINIMAL SELF-SERVICE VIEW (users without operational overview)
     ========================================================= */

  if (!hasOperationalOverview) {
    const myAttendance = mySelfSummary.todayAttendance
    const myRecord = mySelfSummary.profile || user
    const shift = myRecord?.shift_details || (typeof myRecord?.shift === 'object' ? myRecord.shift : null)
    const totalRemainingLeaves = (mySelfSummary.balances || [])
      .filter((b) => b.is_paid !== false)
      .reduce((acc, b) => acc + Number(b.remaining || 0), 0)
    const struct = mySelfSummary.structure
    const monthlyPay = struct
      ? Number(struct.basic || 0) +
        Number(struct.allowances || 0) +
        Number(struct.incentives || 0) +
        Number(struct.bonus || 0) +
        Number(struct.other || 0)
      : Number(myRecord?.monthly_salary || 0)

    return (
      <div className="dash">
        {/* Header / Top Photo Banner */}
        <section className="dash-hero top-banner">
          <div className="dash-hero-text">
            <span className="page-hero-pill">
              🏢 {companyName} Employee Workspace
            </span>
            <h1>
              {greeting}, {displayName}! <span>👋</span>
            </h1>
            <p>
              Your personal attendance, shift schedule, leave requests and payslips.
            </p>
            <div className="dash-hero-meta-row">
              <span>📅 {formattedToday}</span>
            </div>
          </div>
        </section>

        {/* Employee Cards — gated per page access */}
        <section className="dash-kpis-grid">
          {canViewAttendance && (
            <div className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#f0fdf4', color: '#16a34a' }}>
                  ✓
                </span>
                <span className="dash-deadline-badge dash-deadline-normal">Today</span>
              </div>
              <div className="dash-kpi-val" style={{ color: myAttendance ? '#16a34a' : '#d97706', fontSize: 20 }}>
                {myAttendance ? myAttendance.status : 'Not Marked'}
              </div>
              <div className="dash-kpi-title">Daily Attendance</div>
              <div className="dash-kpi-footer">
                <Link to="/hrms/attendance" style={{ color: '#2563eb', fontWeight: 600, textDecoration: 'none' }}>
                  Mark Attendance →
                </Link>
              </div>
            </div>
          )}

          {canViewHolidaysShifts && (
            <div className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#eff6ff', color: '#2563eb' }}>
                  🕒
                </span>
                <span className="dash-deadline-badge dash-deadline-normal">Shift</span>
              </div>
              <div className="dash-kpi-val" style={{ fontSize: 18 }}>
                {shift?.name || myRecord?.shift_name || 'Unassigned'}
              </div>
              <div className="dash-kpi-title">Assigned Timings</div>
              <div className="dash-kpi-footer">
                <span>
                  {shift?.start_time && shift?.end_time
                    ? `${shift.start_time} - ${shift.end_time}`
                    : 'Check schedule'}
                </span>
              </div>
            </div>
          )}

          {canViewLeave && (
            <div className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#fefce8', color: '#ca8a04' }}>
                  🌴
                </span>
                <span className="dash-deadline-badge dash-deadline-normal">Balance</span>
              </div>
              <div className="dash-kpi-val" style={{ color: '#ca8a04' }}>
                {totalRemainingLeaves} Days
              </div>
              <div className="dash-kpi-title">Paid Leave Balance</div>
              <div className="dash-kpi-footer">
                <Link to="/hrms/leave" style={{ color: '#2563eb', fontWeight: 600, textDecoration: 'none' }}>
                  Apply Leave →
                </Link>
              </div>
            </div>
          )}

          {canViewSelfService && (
            <div className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#f5f3ff', color: '#7c3aed' }}>
                  💳
                </span>
                <span className="dash-deadline-badge dash-deadline-normal">Payroll</span>
              </div>
              <div className="dash-kpi-val" style={{ color: '#16a34a', fontSize: 20 }}>
                {monthlyPay > 0 ? `₹${monthlyPay.toLocaleString('en-IN')}` : 'Not Set'}
              </div>
              <div className="dash-kpi-title">Configured Gross Pay</div>
              <div className="dash-kpi-footer">
                <Link to="/hrms/my-salary" style={{ color: '#2563eb', fontWeight: 600, textDecoration: 'none' }}>
                  Download Salary Slip →
                </Link>
              </div>
            </div>
          )}
        </section>

        {/* Quick Actions Panel */}
        <div className="dash-panel">
          <div className="dash-panel-header">
            <div>
              <h3>Quick Links</h3>
              <p>Shortcuts to modules available on your account</p>
            </div>
          </div>
          <div className="dash-modules-grid">
            {canViewAttendance && (
              <Link to="/hrms/attendance" className="dash-module-card">
                <div className="dash-module-icon" style={{ background: '#eff6ff', color: '#2563eb' }}>📅</div>
                <div className="dash-module-info">
                  <span className="dash-module-name">Attendance</span>
                  <span className="dash-module-desc">Log daily check-ins</span>
                </div>
              </Link>
            )}
            {canViewLeave && (
              <Link to="/hrms/leave" className="dash-module-card">
                <div className="dash-module-icon" style={{ background: '#fefce8', color: '#ca8a04' }}>🏖️</div>
                <div className="dash-module-info">
                  <span className="dash-module-name">Leave Requests</span>
                  <span className="dash-module-desc">Submit time off</span>
                </div>
              </Link>
            )}
            {canViewHolidaysShifts && (
              <Link to="/hrms/shifts" className="dash-module-card">
                <div className="dash-module-icon" style={{ background: '#f5f3ff', color: '#7c3aed' }}>⏰</div>
                <div className="dash-module-info">
                  <span className="dash-module-name">My Shift</span>
                  <span className="dash-module-desc">View schedule &amp; timings</span>
                </div>
              </Link>
            )}
            {canViewSelfService && (
              <Link to="/hrms/my-salary" className="dash-module-card">
                <div className="dash-module-icon" style={{ background: '#f0fdf4', color: '#16a34a' }}>💰</div>
                <div className="dash-module-info">
                  <span className="dash-module-name">My Payslip</span>
                  <span className="dash-module-desc">Download salary slips</span>
                </div>
              </Link>
            )}
          </div>
        </div>
      </div>
    )
  }

  /* =========================================================
     ADMIN / MANAGEMENT FULL COMPANY DASHBOARD
     ========================================================= */

  return (
    <div className="dash">
      {/* 1. Header / Top Pharmaceutical Photo Banner */}
      <section className="dash-hero top-banner">
        <div className="dash-hero-text">
          <span className="page-hero-pill">
            🏢 {companyName} Pharmaceutical Workspace
          </span>
          <h1>
            {greeting}, {displayName}! <span>👋</span>
          </h1>
          <p>
            {isCompanyB
              ? 'Formulations, manufacturing batches, compliance and commercial operations.'
              : 'Pharmaceutical manufacturing, quality assurance, inventory and regulatory overview.'}
          </p>
          <div className="dash-hero-meta-row">
            <span>📅 {formattedToday}</span>
            <span>&middot;</span>
            <span className="dash-hero-status-pill">● Live System Active</span>
          </div>
        </div>
      </section>

      {/* 2. Analytics Timeframe Filter Bar */}
      <section className="dash-filter-bar">
        <div className="dash-filter-bar-left">
          <span className="dash-filter-bar-title">
            <span className="dash-filter-icon">📅</span>
            <span>Analytics Timeframe:</span>
          </span>
          <div className="dash-date-btn-group">
            <button
              type="button"
              className={`dash-date-btn ${dateRange === 'ALL' ? 'active' : ''}`}
              onClick={() => setDateRange('ALL')}
            >
              All Time
            </button>
            <button
              type="button"
              className={`dash-date-btn ${dateRange === 'TODAY' ? 'active' : ''}`}
              onClick={() => setDateRange('TODAY')}
            >
              Today
            </button>
            <button
              type="button"
              className={`dash-date-btn ${dateRange === 'THIS_WEEK' ? 'active' : ''}`}
              onClick={() => setDateRange('THIS_WEEK')}
            >
              This Week
            </button>
            <button
              type="button"
              className={`dash-date-btn ${dateRange === 'THIS_MONTH' ? 'active' : ''}`}
              onClick={() => setDateRange('THIS_MONTH')}
            >
              This Month
            </button>
            <button
              type="button"
              className={`dash-date-btn ${dateRange === 'THIS_YEAR' ? 'active' : ''}`}
              onClick={() => setDateRange('THIS_YEAR')}
            >
              This Year
            </button>
            <button
              type="button"
              className={`dash-date-btn ${dateRange === 'CUSTOM' ? 'active' : ''}`}
              onClick={() => setDateRange('CUSTOM')}
            >
              Custom
            </button>
          </div>
        </div>

        <div className="dash-filter-bar-right">
          <span className="dash-filter-company-tag">
            Active Workspace: <strong>{companyName}</strong>
          </span>
        </div>
      </section>

      {/* Custom Date Pickers (Shown if CUSTOM selected) */}
      {dateRange === 'CUSTOM' && (
        <div className="dash-custom-dates-bar">
          <span style={{ fontSize: 13, fontWeight: 600, color: '#334155' }}>Custom Date Range:</span>
          <input
            type="date"
            value={customStart}
            onChange={(e) => setCustomStart(e.target.value)}
            className="company-input"
            style={{ width: 'auto', height: 36, minHeight: 36, padding: '4px 10px' }}
          />
          <span style={{ color: '#94a3b8' }}>to</span>
          <input
            type="date"
            value={customEnd}
            onChange={(e) => setCustomEnd(e.target.value)}
            className="company-input"
            style={{ width: 'auto', height: 36, minHeight: 36, padding: '4px 10px' }}
          />
        </div>
      )}

      {/* 2. Clickable KPI Cards Row (gated by page access) */}
      <section className="dash-kpis-grid">
        {canViewOrders && (
          <>
            {/* Card 1: Total Orders */}
            <Link to="/orders" className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#eff6ff', color: '#2563eb' }}>
                  📋
                </span>
                <Sparkline data={ordersTrendData.map((d) => d.value)} color="#2563eb" />
              </div>
              <div className="dash-kpi-val">{kpiData.totalOrders ?? '—'}</div>
              <div className="dash-kpi-title">Total Orders</div>
              <div className="dash-kpi-footer">
                <span>View Orders →</span>
              </div>
            </Link>

            {/* Card 2: Pending Orders */}
            <Link to="/orders" className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#fefce8', color: '#ca8a04' }}>
                  ⏳
                </span>
              </div>
              <div className="dash-kpi-val" style={{ color: '#ca8a04' }}>
                {kpiData.pendingOrders ?? '—'}
              </div>
              <div className="dash-kpi-title">Pending Orders</div>
              <div className="dash-kpi-footer">
                <span>In production/draft</span>
                <span style={{ color: '#ca8a04', fontWeight: 600 }}>Needs Action →</span>
              </div>
            </Link>

            {/* Card 3: Overdue Orders */}
            <Link to="/orders" className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#fef2f2', color: '#dc2626' }}>
                  ⚠️
                </span>
              </div>
              <div className="dash-kpi-val" style={{ color: '#dc2626' }}>
                {kpiData.overdueOrders ?? '—'}
              </div>
              <div className="dash-kpi-title">Overdue Orders</div>
              <div className="dash-kpi-footer">
                <span style={{ color: '#dc2626', fontWeight: 600 }}>Past Deadline</span>
                <span>Review →</span>
              </div>
            </Link>
          </>
        )}

        {canViewProducts && (
          <>
            {/* Card 4: Total Products */}
            <Link to="/products" className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#eff6ff', color: '#0284c7' }}>
                  💊
                </span>
              </div>
              <div className="dash-kpi-val">{kpiData.totalProducts ?? '—'}</div>
              <div className="dash-kpi-title">Formulation SKUs</div>
              <div className="dash-kpi-footer">
                <span>Catalog items</span>
                <span>View Products →</span>
              </div>
            </Link>

            {/* Card 5: Low Stock Items */}
            <Link to="/products" className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#fff7ed', color: '#ea580c' }}>
                  📉
                </span>
              </div>
              <div className="dash-kpi-val" style={{ color: '#ea580c' }}>
                {kpiData.lowStockProducts ?? '—'}
              </div>
              <div className="dash-kpi-title">Low Stock Items</div>
              <div className="dash-kpi-footer">
                <span style={{ color: '#ea580c', fontWeight: 600 }}>{realStoreSummary?.features?.low_stock?.configured === false ? 'Set reorder levels' : 'At/below reorder'}</span>
                <span>Replenish →</span>
              </div>
            </Link>
          </>
        )}

        {canViewInvoices && (
          <>
            {/* Card 6: Total Invoiced Revenue */}
            <Link to="/invoices" className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#f5f3ff', color: '#7c3aed' }}>
                  ₹
                </span>
              </div>
              <div className="dash-kpi-val" style={{ color: '#7c3aed', fontSize: 20 }}>
                {totalInvoiced === null ? '—' : `₹${totalInvoiced.toLocaleString('en-IN', { maximumFractionDigits: 2 })}`}
              </div>
              <div className="dash-kpi-title">Total Invoiced</div>
              <div className="dash-kpi-footer">
                <span>In range</span>
                <span>Invoices →</span>
              </div>
            </Link>

          </>
        )}

        {canViewOrders && (
          <>
            {/* Card 7: Confirmed Order Value */}
            <Link to="/orders" className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#f0fdf4', color: '#16a34a' }}>
                  💵
                </span>
              </div>
              <div className="dash-kpi-val" style={{ color: '#16a34a', fontSize: 20 }}>
                {kpiData.confirmedValue === null ? '—' : `₹${kpiData.confirmedValue.toLocaleString('en-IN', { maximumFractionDigits: 0 })}`}
              </div>
              <div className="dash-kpi-title">Confirmed Order Value</div>
              <div className="dash-kpi-footer">
                <span style={{ color: '#16a34a', fontWeight: 600 }}>Confirmed orders</span>
                <span>Orders →</span>
              </div>
            </Link>

            {/* Card 8: Outstanding Balance */}
            <Link to="/orders" className="dash-kpi-link">
              <div className="dash-kpi-head">
                <span className="dash-kpi-icon" style={{ background: '#fff1f2', color: '#e11d48' }}>
                  🧾
                </span>
              </div>
              <div className="dash-kpi-val" style={{ color: '#e11d48', fontSize: 20 }}>
                {kpiData.draftValue === null ? '—' : `₹${kpiData.draftValue.toLocaleString('en-IN', { maximumFractionDigits: 0 })}`}
              </div>
              <div className="dash-kpi-title">Draft Order Value</div>
              <div className="dash-kpi-footer">
                <span style={{ color: '#e11d48', fontWeight: 600 }}>Unconfirmed orders</span>
                <span>Track →</span>
              </div>
            </Link>
          </>
        )}

        {canViewEmployees && (
          <Link to="/hrms/employees" className="dash-kpi-link">
            <div className="dash-kpi-head">
              <span className="dash-kpi-icon" style={{ background: '#f0fdfa', color: '#0d9488' }}>
                👥
              </span>
            </div>
            <div className="dash-kpi-val">{kpiData.totalEmployees}</div>
            <div className="dash-kpi-title">Staff Members</div>
            <div className="dash-kpi-footer">
              <span>Active roster</span>
              <span>HRMS →</span>
            </div>
          </Link>
        )}

        {(canViewHrDash || canViewEmployees) && canViewAttendance && (
          <Link to="/hrms/attendance" className="dash-kpi-link">
            <div className="dash-kpi-head">
              <span className="dash-kpi-icon" style={{ background: '#ecfdf5', color: '#059669' }}>
                ✅
              </span>
              {realHrmsSummary?.attendanceTrend?.length > 1 && (
                <Sparkline data={realHrmsSummary.attendanceTrend.map((d) => d.value)} color="#059669" />
              )}
            </div>
            <div className="dash-kpi-val" style={{ color: '#059669' }}>
              {kpiData.presentToday}
            </div>
            <div className="dash-kpi-title">Present Today</div>
            <div className="dash-kpi-footer">
              <span style={{ color: '#059669', fontWeight: 600 }}>Attendance Marked</span>
              <span>Roster →</span>
            </div>
          </Link>
        )}
      </section>

      {/* 3. Deep-Dive Analytics & Charts Grid */}
      {(canViewOrders || canViewInvoices || canViewProducts) && (
        <section className="dash-sections-grid">
          {canViewOrders && (
            <>
              {/* Chart A: Orders Trend Over Time */}
              <div className="dash-panel">
                <div className="dash-panel-header">
                  <div>
                    <h3>Orders Velocity Trend</h3>
                    <p>Daily volume from the latest 100 orders</p>
                  </div>
                  <span style={{ fontSize: 13, fontWeight: 700, color: '#2563eb' }}>
                    {kpiData.totalOrders ?? '—'} Orders
                  </span>
                </div>
                <AreaTrendChart data={ordersTrendData} color="#2563eb" />
              </div>

              {/* Chart B: Orders by Status Donut */}
              <div className="dash-panel">
                <div className="dash-panel-header">
                  <div>
                    <h3>Orders Pipeline Distribution</h3>
                    <p>Status breakdown from the latest 100 orders</p>
                  </div>
                  <Link to="/orders" style={{ fontSize: 12, fontWeight: 600, color: '#2563eb', textDecoration: 'none' }}>
                    View Pipeline →
                  </Link>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-around', gap: 20, flexWrap: 'wrap' }}>
                  <div style={{ width: 140, height: 140 }}>
                    <DonutChart
                      data={ordersStatusData}
                      centerValue={String(filteredOrders.length)}
                      centerLabel="Orders"
                    />
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: 8, minWidth: 160 }}>
                    {ordersStatusData.map((item) => (
                      <div key={item.label} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 12 }}>
                        <span style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                          <span style={{ width: 10, height: 10, borderRadius: 2, background: item.color }} />
                          <span style={{ color: '#334155', fontWeight: 500 }}>{item.label}</span>
                        </span>
                        <strong style={{ color: '#0f172a' }}>{item.value}</strong>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </>
          )}

          {canViewInvoices && (
            <div className="dash-panel">
              <div className="dash-panel-header">
                <div>
                  <h3>Order Value vs Confirmed Value</h3>
                  <p>INR values from the latest 100 orders</p>
                </div>
                <Link to="/invoices" style={{ fontSize: 12, fontWeight: 600, color: '#2563eb', textDecoration: 'none' }}>
                  View Invoices →
                </Link>
              </div>
              <GroupedBarChart data={revenueComparisonData} />
            </div>
          )}

          {canViewProducts && (
            <div className="dash-panel">
              <div className="dash-panel-header">
                <div>
                  <h3>Formulation Stock Availability</h3>
                  <p>Current on-hand inventory vs minimum threshold</p>
                </div>
                <Link to="/products" style={{ fontSize: 12, fontWeight: 600, color: '#2563eb', textDecoration: 'none' }}>
                  All Products →
                </Link>
              </div>

              {companyProducts.length === 0 ? (
                <div style={{ padding: '30px 10px', textAlign: 'center', color: '#64748b', fontSize: 13 }}>
                  📦 No products created for {companyName} yet.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                  {companyProducts.slice(0, 5).map((p) => {
                    const stock = Number(p.current_stock || 0)
                    const reorder = Number(p.reorder_level || 0)
                    const isLow = stock <= reorder
                    const maxBar = Math.max(reorder * 2, stock, 100)
                    const pct = Math.min((stock / maxBar) * 100, 100)

                    return (
                      <div key={p.id}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, marginBottom: 4 }}>
                          <span style={{ fontWeight: 600, color: '#1e293b' }}>{p.name} ({p.code})</span>
                          <span style={{ color: isLow ? '#dc2626' : '#16a34a', fontWeight: 700 }}>
                            {stock} {p.uom || 'units'} {isLow && '⚠️ Low'}
                          </span>
                        </div>
                        <div className="ci-progress-bar-bg" style={{ height: 8 }}>
                          <div
                            className="ci-progress-segment"
                            style={{
                              width: `${Math.max(pct, 5)}%`,
                              background: isLow ? '#dc2626' : '#16a34a',
                            }}
                          />
                        </div>
                      </div>
                    )
                  })}
                </div>
              )}
            </div>
          )}
        </section>
      )}

      {/* 4. Lists & Operations Tables Grid */}
      {(canViewOrders || canViewProducts) && (
        <section className="dash-sections-grid">
          {canViewOrders && (
            <div className="dash-panel">
              <div className="dash-panel-header">
                <div>
                  <h3>Upcoming Order Deadlines</h3>
                  <p>Delivery deadlines sorted by urgency</p>
                </div>
                <Link to="/orders" style={{ fontSize: 12, fontWeight: 600, color: '#2563eb', textDecoration: 'none' }}>
                  View All Orders →
                </Link>
              </div>

              {upcomingDeadlines.length === 0 ? (
                <div style={{ padding: '24px 10px', textAlign: 'center', color: '#64748b', fontSize: 13 }}>
                  ✓ No orders with upcoming deadlines in this workspace.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                  {upcomingDeadlines.map((ord) => {
                    const deadline = ord.requested_delivery_date || ord.delivery_deadline || ord.delivery_date
                    const badge = getDeadlineBadge(deadline, ord.status)
                    const cust = (erpState.customers || []).find((c) => Number(c.id) === Number(ord.customer))
                    const amount = Number(ord.subtotal || ord.total_amount || 0)

                    return (
                      <div
                        key={ord.id}
                        style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          padding: '10px 14px',
                          background: '#f8fafc',
                          border: '1px solid #e2e8f0',
                          borderRadius: 10,
                        }}
                      >
                        <div>
                          <div style={{ fontWeight: 700, color: '#0f172a', fontSize: 13 }}>
                            {ord.reference || ord.number || `SO-${ord.id}`} &middot; {ord.customer_name || cust?.name || 'Customer'}
                          </div>
                          <div style={{ fontSize: 11, color: '#64748b', marginTop: 2 }}>
                            Deadline: {deadline || 'N/A'} &middot; ₹{amount.toLocaleString('en-IN')}
                          </div>
                        </div>
                        <span className={`dash-deadline-badge ${badge.className}`}>{badge.label}</span>
                      </div>
                    )
                  })}
                </div>
              )}
            </div>
          )}

          {canViewProducts && (
            <div className="dash-panel">
              <div className="dash-panel-header">
                <div>
                  <h3>Low Stock Inventory Alerts</h3>
                  <p>Formulations requiring batch production</p>
                </div>
                <Link to="/products" style={{ fontSize: 12, fontWeight: 600, color: '#2563eb', textDecoration: 'none' }}>
                  Restock Products →
                </Link>
              </div>

              {lowStockAlerts.length === 0 ? (
                <div style={{ padding: '24px 10px', textAlign: 'center', color: '#64748b', fontSize: 13 }}>
                  ✓ All {companyName} products are above minimum safety stock.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                  {lowStockAlerts.map((prod) => (
                    <div
                      key={prod.id}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        padding: '10px 14px',
                        background: '#fef2f2',
                        border: '1px solid #fecaca',
                        borderRadius: 10,
                      }}
                    >
                      <div>
                        <strong style={{ color: '#991b1b', fontSize: 13 }}>{prod.code}</strong> &middot; {prod.name}
                        <div style={{ fontSize: 11, color: '#64748b', marginTop: 2 }}>
                          Current: <strong style={{ color: '#dc2626' }}>{prod.current_stock || 0}</strong> &middot; Reorder: {prod.reorder_level || 0} {prod.uom}
                        </div>
                      </div>
                      <Link
                        to="/products"
                        style={{
                          padding: '4px 10px',
                          borderRadius: 6,
                          fontSize: 11,
                          fontWeight: 700,
                          background: '#ffffff',
                          color: '#dc2626',
                          border: '1px solid #fca5a5',
                          textDecoration: 'none',
                        }}
                      >
                        Adjust Stock →
                      </Link>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </section>
      )}

      {/* 5. Recent Activity Feed & HR Snapshot */}
      {(canViewAudit || canViewHrDash) && (
        <section className="dash-sections-grid">
          {canViewAudit && (
            <div className="dash-panel">
              <div className="dash-panel-header">
                <div>
                  <h3>Recent Workspace Activity</h3>
                  <p>Audit trail events for {companyName}</p>
                </div>
                <Link to="/hrms/audit-log" style={{ fontSize: 12, fontWeight: 600, color: '#2563eb', textDecoration: 'none' }}>
                  Full Audit Log →
                </Link>
              </div>

              {companyAuditLogs.length === 0 ? (
                <div style={{ padding: '24px 10px', textAlign: 'center', color: '#64748b', fontSize: 13 }}>
                  No recent audit activity recorded for this workspace.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                  {companyAuditLogs.map((log) => (
                    <div
                      key={log.id}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        padding: '8px 12px',
                        background: '#f8fafc',
                        borderRadius: 8,
                        border: '1px solid #f1f5f9',
                        fontSize: 12,
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                        <span style={{ width: 8, height: 8, borderRadius: 4, background: '#2563eb' }} />
                        <div>
                          <strong style={{ color: '#0f172a' }}>{log.action}</strong>
                          <div style={{ color: '#64748b', fontSize: 11 }}>{log.description}</div>
                        </div>
                      </div>
                      <span style={{ color: '#94a3b8', fontSize: 11, whiteSpace: 'nowrap' }}>
                        {formatRelativeTime(log.timestamp)}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {canViewHrDash && (
            <div className="dash-panel">
              <div className="dash-panel-header">
                <div>
                  <h3>HR &amp; Team Snapshot</h3>
                  <p>Workforce presence and upcoming leaves</p>
                </div>
                <Link to="/hrms" style={{ fontSize: 12, fontWeight: 600, color: '#2563eb', textDecoration: 'none' }}>
                  HRMS Overview →
                </Link>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 10 }}>
                  <div style={{ padding: '12px', background: '#f8fafc', borderRadius: 10, textAlign: 'center', border: '1px solid #e2e8f0' }}>
                    <div style={{ fontSize: 20, fontWeight: 800, color: '#0f172a' }}>{hrSnapshot.totalEmployees}</div>
                    <div style={{ fontSize: 11, color: '#64748b', fontWeight: 600, marginTop: 2 }}>Total Staff</div>
                  </div>
                  <div style={{ padding: '12px', background: '#f0fdf4', borderRadius: 10, textAlign: 'center', border: '1px solid #bbf7d0' }}>
                    <div style={{ fontSize: 20, fontWeight: 800, color: '#16a34a' }}>{hrSnapshot.presentToday}</div>
                    <div style={{ fontSize: 11, color: '#16a34a', fontWeight: 600, marginTop: 2 }}>Present Today</div>
                  </div>
                  <div style={{ padding: '12px', background: '#fefce8', borderRadius: 10, textAlign: 'center', border: '1px solid #fde68a' }}>
                    <div style={{ fontSize: 20, fontWeight: 800, color: '#ca8a04' }}>{hrSnapshot.onLeaveToday}</div>
                    <div style={{ fontSize: 11, color: '#ca8a04', fontWeight: 600, marginTop: 2 }}>On Leave</div>
                  </div>
                </div>

                {hrSnapshot.upcomingHolidays.length > 0 && (
                  <div style={{ padding: '10px 14px', background: '#eff6ff', borderRadius: 8, border: '1px solid #bfdbfe', fontSize: 12 }}>
                    <strong style={{ color: '#1d4ed8' }}>Upcoming Holiday:</strong>{' '}
                    {hrSnapshot.upcomingHolidays[0].name} ({hrSnapshot.upcomingHolidays[0].date})
                  </div>
                )}
              </div>
            </div>
          )}
        </section>
      )}

      {/* 6. Main Module Shortcuts Grid — strictly gated per page access */}
      <section className="dash-panel" style={{ marginTop: 4 }}>
        <div className="dash-panel-header">
          <div>
            <h3>{companyName} Modules</h3>
            <p>Direct navigation across departments enabled on your account</p>
          </div>
        </div>

        <div className="dash-modules-grid">
          {canViewProducts && (
            <Link to="/products" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#eff6ff', color: '#2563eb' }}>💊</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Products &amp; Formulations</span>
                <span className="dash-module-desc">Formulations, Revisions, Batches</span>
                <span className="dash-module-count">{totalProducts ?? '—'} items</span>
              </div>
            </Link>
          )}

          {canViewOrders && (
            <Link to="/orders" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#f0fdf4', color: '#16a34a' }}>📋</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Commercial Orders</span>
                <span className="dash-module-desc">Customer Orders &amp; Dispatches</span>
                <span className="dash-module-count">{companyOrders.length} orders</span>
              </div>
            </Link>
          )}

          {canView('production') && (
            <Link to="/production" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#fff7ed', color: '#f97316' }}>🏭</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Production &amp; BMR</span>
                <span className="dash-module-desc">Batch Manufacturing &amp; Status</span>
                <span className="dash-module-count">Operations</span>
              </div>
            </Link>
          )}

          {canViewInvoices && (
            <Link to="/invoices" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#f5f3ff', color: '#7c3aed' }}>🧾</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Invoicing &amp; GST</span>
                <span className="dash-module-desc">Tax Invoices, E-Way &amp; Collections</span>
                <span className="dash-module-count">{companyInvoices?.length ?? '—'} invoices</span>
              </div>
            </Link>
          )}

          {canView('dispatch') && (
            <Link to="/dispatch" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#fefce8', color: '#854d0e' }}>🚚</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Dispatch Tracking</span>
                <span className="dash-module-desc">Shipment &amp; Readiness</span>
                <span className="dash-module-count">Dispatch</span>
              </div>
            </Link>
          )}

          {canView('records') && (
            <Link to="/records" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#f5f3ff', color: '#6d28d9' }}>📁</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Records</span>
                <span className="dash-module-desc">Dossiers &amp; Documentation</span>
                <span className="dash-module-count">Archives</span>
              </div>
            </Link>
          )}

          {canView('quality_control') && (
            <Link to="/qc" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#fff1f2', color: '#e11d48' }}>🔬</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Quality Control (QC)</span>
                <span className="dash-module-desc">Batch Release &amp; Testing</span>
                <span className="dash-module-count">Active Lab</span>
              </div>
            </Link>
          )}

          {canView('quality_assurance') && (
            <Link to="/quality" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#fefce8', color: '#ca8a04' }}>🛡️</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Quality Assurance (QA)</span>
                <span className="dash-module-desc">CAPA, SOPs &amp; Compliance</span>
                <span className="dash-module-count">Audits</span>
              </div>
            </Link>
          )}

          {canView('customers') && (
            <Link to="/customer-management" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#ecfdf5', color: '#059669' }}>🤝</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Customers</span>
                <span className="dash-module-desc">Clients &amp; Trade Accounts</span>
                <span className="dash-module-count">Directory</span>
              </div>
            </Link>
          )}

          {canViewUsers && (
            <Link to="/companies" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#eff6ff', color: '#1d4ed8' }}>🔑</div>
              <div className="dash-module-info">
                <span className="dash-module-name">User Management</span>
                <span className="dash-module-desc">Users &amp; Page Access</span>
                <span className="dash-module-count">Administration</span>
              </div>
            </Link>
          )}

          {canViewHrDash && (
            <Link to="/hrms" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#f0fdfa', color: '#0d9488' }}>👥</div>
              <div className="dash-module-info">
                <span className="dash-module-name">HRMS &amp; Staff</span>
                <span className="dash-module-desc">Shifts, Attendance &amp; Payroll</span>
                <span className="dash-module-count">{kpiData.totalEmployees} staff</span>
              </div>
            </Link>
          )}

          {canViewAttendance && (
            <Link to="/hrms/attendance" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#eff6ff', color: '#2563eb' }}>📅</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Attendance</span>
                <span className="dash-module-desc">Daily Check-In &amp; Roster</span>
                <span className="dash-module-count">HRMS</span>
              </div>
            </Link>
          )}

          {canViewLeave && (
            <Link to="/hrms/leave" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#fefce8', color: '#ca8a04' }}>🏖️</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Leave Requests</span>
                <span className="dash-module-desc">Balances &amp; Time Off</span>
                <span className="dash-module-count">HRMS</span>
              </div>
            </Link>
          )}

          {canViewSelfService && (
            <Link to="/hrms/my-salary" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#f0fdf4', color: '#16a34a' }}>💰</div>
              <div className="dash-module-info">
                <span className="dash-module-name">My Salary</span>
                <span className="dash-module-desc">Salary Slip &amp; Self Service</span>
                <span className="dash-module-count">Self Service</span>
              </div>
            </Link>
          )}

          {hasInventoryAccess && (
            <Link to="/inventory" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#fdf4ff', color: '#c026d3' }}>🏬</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Common Store</span>
                <span className="dash-module-desc">Shared Inventory &amp; Raw Materials</span>
                <span className="dash-module-count">Shared Warehouse</span>
              </div>
            </Link>
          )}

          {canViewAudit && (
            <Link to="/hrms/reports" className="dash-module-card">
              <div className="dash-module-icon" style={{ background: '#f8fafc', color: '#475569' }}>📊</div>
              <div className="dash-module-info">
                <span className="dash-module-name">Reports &amp; Audits</span>
                <span className="dash-module-desc">Regulatory &amp; Operations Summaries</span>
                <span className="dash-module-count">Live Logs</span>
              </div>
            </Link>
          )}
        </div>
      </section>
    </div>
  )
}
