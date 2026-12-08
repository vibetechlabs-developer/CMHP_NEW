import { useEffect, useMemo, useState } from 'react'
import { useSelector } from 'react-redux'

import useAuth from '../../hooks/useAuth'
import usePageAccess from '../../hooks/usePageAccess'
import Alert from '../../components/Alert'
import Button from '../../components/Button'
import Modal from '../inventory/components/Modal'
import { getErrorMessage } from '../../utils/errors'
import { selectActiveCompanyId } from '../../utils/companySelectors'

import { hrService } from './hrService'
import {
  companyDisplayName,
  currentMonthStr,
  formatTime,
  formatTime24,
  todayStr,
} from './hrUtils'
import { allowedCompanyIds } from './permissions'
import { logAudit } from '../../utils/audit'
import { formatDateTimeIN } from '../../utils/formatters'

import PageHeader from '../../components/PageHeader'
import '../companies/Companies.css'
import './Hrms.css'


const STATUS_OPTIONS = [
  ['PRESENT', 'Present'],
  ['ABSENT', 'Absent'],
  ['HALF_DAY', 'Half Day'],
  ['LATE', 'Late'],
  ['EARLY_EXIT', 'Early Exit'],
  ['MISSING_PUNCH', 'Missing Punch'],
  ['LEAVE', 'On Leave'],
  ['HOLIDAY', 'Holiday'],
  ['WEEKLY_OFF', 'Weekly Off'],
  ['WFH', 'Work From Home'],
]

const STATUS_LABEL = Object.fromEntries(STATUS_OPTIONS)

const timeOf = (iso) => formatTime(iso) || '—'

export default function Attendance() {
  const { user } = useAuth()
  const { canEdit } = usePageAccess()
  const activeCompanyId = useSelector(selectActiveCompanyId)

  const scopedCompanies = allowedCompanyIds(user)
  const canManageTeam = canEdit('attendance')

  // Sub-tabs: 'roster' (Daily Roster & Self Punch), 'calendar' (Monthly Calendar & Summary), 'regularization' (Requests)
  const [activeTab, setActiveTab] = useState('roster')

  const [myToday, setMyToday] = useState(null)
  const [myHistory, setMyHistory] = useState([])
  const [busy, setBusy] = useState(false)
  const [myError, setMyError] = useState('')
  const [successMsg, setSuccessMsg] = useState('')

  const [date, setDate] = useState(todayStr())
  const [roster, setRoster] = useState([])
  const [rosterLoading, setRosterLoading] = useState(false)
  const [rosterError, setRosterError] = useState('')

  // Holidays & Leave Requests in scope
  const [holidays, setHolidays] = useState([])
  const [leaves, setLeaves] = useState([])
  const [shifts, setShifts] = useState([])
  const [departments, setDepartments] = useState([])

  // Search & Filter for Daily Roster
  const [search, setSearch] = useState('')
  const [deptFilter, setDeptFilter] = useState('ALL')
  const [statusFilter, setStatusFilter] = useState('ALL')

  // Bulk Marking Modal
  const [bulkModalOpen, setBulkModalOpen] = useState(false)
  const [bulkStatus, setBulkStatus] = useState('PRESENT')
  const [bulkCompany, setBulkCompany] = useState('ALL')
  const [bulkOverwrite, setBulkOverwrite] = useState(false)
  const [bulkSaving, setBulkSaving] = useState(false)

  // Edit / Adjust Individual Attendance Modal
  const [editModalData, setEditModalData] = useState(null)
  const [editForm, setEditForm] = useState({
    status: 'PRESENT',
    check_in: '09:00',
    check_out: '18:00',
    remarks: '',
  })
  const [editSaving, setEditSaving] = useState(false)

  // Monthly Calendar Tab State
  const [selectedMonth, setSelectedMonth] = useState(currentMonthStr())
  const [selectedEmpId, setSelectedEmpId] = useState(String(user?.id || ''))
  const [monthAttendanceRecords, setMonthAttendanceRecords] = useState([])
  const [monthlyViewMode, setMonthlyViewMode] = useState('matrix') // 'matrix' | 'calendar'

  // Regularization Tab State (backed by PostgreSQL API per company)
  const [regularizations, setRegularizations] = useState([])
  const [payrollRuns, setPayrollRuns] = useState([])
  const [regModalOpen, setRegModalOpen] = useState(false)
  const [regForm, setRegForm] = useState({
    date: todayStr(),
    check_in: '09:00',
    check_out: '18:00',
    reason: '',
  })

  // Check if month is locked by processed payroll in the ACTIVE company
  const isMonthLocked = useMemo(() => {
    const monthPrefix = (activeTab === 'calendar' ? selectedMonth : date).slice(0, 7)
    return payrollRuns.some(
      (r) =>
        r.month === monthPrefix &&
        ['PROCESSED', 'APPROVED', 'PAID'].includes(String(r.status || '').toUpperCase())
    )
  }, [date, selectedMonth, activeTab, payrollRuns])

  const loadRegularizationsAndLocks = async () => {
    try {
      const [regRes, runsRes] = await Promise.all([
        hrService.getRegularizations().catch(() => ({ data: [] })),
        hrService.getPayrollRuns().catch(() => ({ data: [] })),
      ])
      setRegularizations(Array.isArray(regRes?.data) ? regRes.data : Array.isArray(regRes) ? regRes : [])
      setPayrollRuns(Array.isArray(runsRes?.data) ? runsRes.data : Array.isArray(runsRes) ? runsRes : [])
    } catch {
      // ignore fallback
    }
  }

  const loadMine = async () => {
    setMyError('')
    try {
      const [todayResponse, historyResponse] = await Promise.all([
        hrService.getMyTodayAttendance(user.id),
        hrService.getMyAttendanceHistory(user.id, 14),
      ])
      setMyToday(todayResponse.data)
      setMyHistory(Array.isArray(historyResponse?.data) ? historyResponse.data : [])
    } catch (err) {
      setMyError(getErrorMessage(err))
    }
  }


  const loadRoster = async (forDate) => {
    if (!canManageTeam) return
    setRosterLoading(true)
    setRosterError('')
    try {
      const [rosterRes, holidaysRes, leavesRes, shiftsRes, deptsRes] = await Promise.all([
        hrService.getAttendanceForDate(forDate, scopedCompanies),
        hrService.getHolidays(scopedCompanies),
        hrService.getLeaveRequests(scopedCompanies, 'APPROVED'),
        hrService.getShifts(scopedCompanies),
        hrService.getDepartments(),
      ])

      const toList = (res) => (Array.isArray(res?.data) ? res.data : Array.isArray(res) ? res : [])
      setRoster(toList(rosterRes))
      setHolidays(toList(holidaysRes))
      setLeaves(toList(leavesRes))
      setShifts(toList(shiftsRes))
      setDepartments(toList(deptsRes).filter((d) => d?.is_active !== false))
    } catch (err) {
      setRosterError(getErrorMessage(err))
    } finally {
      setRosterLoading(false)
    }
  }


  useEffect(() => {
    loadMine()
    loadRegularizationsAndLocks()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeCompanyId])

  useEffect(() => {
    loadRoster(date)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [date, canManageTeam, activeCompanyId])

  useEffect(() => {
    if (activeTab === 'calendar' && /^\d{4}-\d{2}$/.test(selectedMonth)) {
      const [year, month] = selectedMonth.split('-').map(Number)
      const startDate = `${selectedMonth}-01`
      const lastDay = new Date(year, month, 0).getDate()
      const endDate = `${selectedMonth}-${String(lastDay).padStart(2, '0')}`

      hrService.getAttendanceRange(startDate, endDate)
        .then((res) => setMonthAttendanceRecords(Array.isArray(res?.data) ? res.data : []))
        .catch(() => setMonthAttendanceRecords([]))
    }
  }, [activeTab, selectedMonth, activeCompanyId])


  // Check In with Shift Grace Time Auto-calculation
  const doCheckIn = async () => {
    if (isMonthLocked) {
      setMyError('Cannot punch attendance: This month is locked by finalized payroll.')
      return
    }

    setBusy(true)
    setMyError('')

    try {
      const userShift = shifts.find((s) => Number(s.id) === Number(user?.profile?.shift || user?.shift))

      await hrService.doCheckIn({
        user: user.id,
        company: user.profile?.primary_company,
        shift: userShift?.id || null,
      })

      logAudit({
        module: 'HRMS',
        entity_type: 'Attendance',
        entity_id: `${user.username} (${todayStr()})`,
        action: 'CHECK_IN',
        description: `Punch In recorded at ${new Date().toLocaleTimeString()} by ${user.username}`,
        user,
      })

      setSuccessMsg('Check-in recorded successfully.')
      await loadMine()
      if (canManageTeam) await loadRoster(date)
    } catch (err) {
      setMyError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }


  // Check Out with Working Hours & Half-Day / Overtime Calculation
  const doCheckOut = async () => {
    if (isMonthLocked) {
      setMyError('Cannot punch attendance: This month is locked by finalized payroll.')
      return
    }

    setBusy(true)
    setMyError('')

    try {
      await hrService.doCheckOut({ user: user.id })

      logAudit({
        module: 'HRMS',
        entity_type: 'Attendance',
        entity_id: `${user.username} (${todayStr()})`,
        action: 'CHECK_OUT',
        description: `Punch Out recorded at ${new Date().toLocaleTimeString()} by ${user.username}`,
        user,
      })

      setSuccessMsg('Check-out recorded successfully.')
      await loadMine()
      if (canManageTeam) await loadRoster(date)
    } catch (err) {
      setMyError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }


  // Manual Status Change on Roster Row
  const markRosterStatus = async (employeeId, status) => {
    if (isMonthLocked) {
      setRosterError('Attendance records for this month are locked by payroll.')
      return
    }
    if (!status) return

    setRosterError('')
    try {
      const existingRow = roster.find((r) => Number(r.employee?.id) === Number(employeeId))
      if (existingRow?.attendance?.id) {
        await hrService.updateAttendance(existingRow.attendance.id, { status })
      } else {
        await hrService.markAttendance({
          user: employeeId,
          company: existingRow?.employee?.primary_company || activeCompanyId || user.profile?.primary_company,
          date,
          status,
        })
      }

      logAudit({
        module: 'HRMS',
        entity_type: 'Attendance',
        entity_id: `Emp #${employeeId} (${date})`,
        action: 'UPDATE',
        description: `Marked attendance as ${status} on ${date}`,
        user,
      })

      await loadRoster(date)
    } catch (err) {
      setRosterError(getErrorMessage(err))
    }
  }


  // Bulk Marking across Roster
  const handleBulkMark = async () => {
    if (isMonthLocked) {
      setRosterError('Cannot bulk mark: Selected month is locked by payroll.')
      setBulkModalOpen(false)
      return
    }

    setBulkSaving(true)
    setRosterError('')

    try {
      const res = await hrService.bulkMarkAttendance({
        date,
        status: bulkStatus,
        overwrite: Boolean(bulkOverwrite),
      })

      const count = (res?.data?.created || 0) + (res?.data?.updated || 0)
      logAudit({
        module: 'HRMS',
        entity_type: 'Attendance',
        entity_id: `Bulk (${date})`,
        action: 'BULK_MARK',
        description: `Bulk marked ${count} employees as ${bulkStatus} for ${date}`,
        user,
      })

      setSuccessMsg(`Bulk marked ${count} employee(s) as ${bulkStatus}.`)
      setBulkModalOpen(false)
      await loadRoster(date)
    } catch (err) {
      setRosterError(getErrorMessage(err))
    } finally {
      setBulkSaving(false)
    }
  }


  // Regularization submission
  const submitRegularization = async (e) => {
    e.preventDefault()
    if (!regForm.reason.trim()) {
      setMyError('Please provide a reason for the regularization request.')
      return
    }

    setBusy(true)
    setMyError('')
    try {
      const res = await hrService.createRegularization({
        date: regForm.date,
        check_in: regForm.check_in,
        check_out: regForm.check_out,
        reason: regForm.reason.trim(),
      })

      logAudit({
        module: 'HRMS',
        entity_type: 'AttendanceRegularization',
        entity_id: String(res?.data?.id || regForm.date),
        action: 'APPLY',
        description: `Submitted attendance regularization for ${regForm.date}`,
        user,
      })

      setRegModalOpen(false)
      setRegForm({ date: todayStr(), check_in: '09:00', check_out: '18:00', reason: '' })
      setSuccessMsg('Regularization request submitted for manager approval.')
      await loadRegularizationsAndLocks()
    } catch (err) {
      setMyError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  // Regularization approval/rejection
  const decideRegularization = async (regId, decision) => {
    if (isMonthLocked) {
      setRosterError('Cannot modify: Month is locked by payroll.')
      return
    }

    const req = regularizations.find((r) => r.id === regId)
    let reason = ''
    if (decision === 'REJECTED') {
      const promptVal = window.prompt('Reason for rejecting regularization (optional):')
      if (promptVal === null) return
      reason = promptVal.trim()
    }

    setRosterError('')
    try {
      await hrService.decideRegularization(regId, decision, reason)

      logAudit({
        module: 'HRMS',
        entity_type: 'AttendanceRegularization',
        entity_id: String(regId),
        action: decision,
        description: `${decision} regularization request for ${req?.employee_name || reqId} on ${req?.date || ''}`,
        user,
      })

      setSuccessMsg(`Regularization request ${decision.toLowerCase()}.`)
      await Promise.all([
        loadRegularizationsAndLocks(),
        canManageTeam ? loadRoster(date) : Promise.resolve(),
      ])
    } catch (err) {
      setRosterError(getErrorMessage(err))
    }
  }


  // Helper: auto-detect if date is holiday or leave
  const getContextualDayBadge = (emp, targetDate) => {
    // Check holiday
    const hol = holidays.find(
      (h) => h.date === targetDate && (!h.company || Number(h.company) === Number(emp.primary_company))
    )
    if (hol) {
      return { status: 'HOLIDAY', label: `Holiday (${hol.name})`, tone: '#fef3c7', text: '#b45309' }
    }

    // Check approved leave
    const leave = leaves.find(
      (l) =>
        Number(l.user) === Number(emp.id) &&
        targetDate >= l.from_date &&
        targetDate <= l.to_date
    )
    if (leave) {
      return { status: 'LEAVE', label: `On Leave (${leave.leave_type_name || 'Approved'})`, tone: '#e0e7ff', text: '#4338ca' }
    }

    return null
  }


  // Monthly Calendar Calculations
  const calendarDays = useMemo(() => {
    if (!/^\d{4}-\d{2}$/.test(String(selectedMonth || ''))) return []
    const [year, month] = selectedMonth.split('-').map(Number)
    const daysInMonth = new Date(year, month, 0).getDate()
    const days = []
    for (let d = 1; d <= daysInMonth; d++) {
      const dayStr = `${selectedMonth}-${String(d).padStart(2, '0')}`
      days.push(dayStr)
    }
    return days
  }, [selectedMonth])

  const employeeMonthSummary = useMemo(() => {
    const empRecords = monthAttendanceRecords.filter(
      (r) => Number(r.user) === Number(selectedEmpId)
    )

    let present = 0
    let late = 0
    let halfDay = 0
    let absent = 0
    let leave = 0
    let holiday = 0
    let totalHours = 0

    empRecords.forEach((r) => {
      if (['PRESENT', 'WFH', 'EARLY_EXIT'].includes(r.status)) present++
      else if (r.status === 'LATE') {
        present++
        late++
      } else if (r.status === 'HALF_DAY') halfDay++
      else if (['ABSENT', 'MISSING_PUNCH'].includes(r.status)) absent++
      else if (r.status === 'LEAVE') leave++
      else if (r.status === 'HOLIDAY') holiday++
      totalHours += Number(r.working_hours) || 0
    })

    return {
      totalMarked: empRecords.length,
      present,
      late,
      halfDay,
      absent,
      leave,
      holiday,
      totalHours: totalHours.toFixed(1),
    }
  }, [monthAttendanceRecords, selectedEmpId])


  // Summary KPI Metrics for Date
  const kpis = useMemo(() => {
    let present = 0
    let absent = 0
    let late = 0
    let halfDay = 0
    let onLeave = 0

    ;(roster || []).forEach((row) => {
      const employee = row?.employee
      if (!employee) return
      const status = row.attendance?.status
      const contextBadge = getContextualDayBadge(employee, date)
      if (contextBadge?.status === 'LEAVE' || status === 'LEAVE') {
        onLeave++
      } else if (['PRESENT', 'WFH', 'EARLY_EXIT'].includes(status)) {
        present++
      } else if (['ABSENT', 'MISSING_PUNCH'].includes(status)) {
        absent++
      } else if (status === 'LATE') {
        present++
        late++
      } else if (status === 'HALF_DAY') {
        halfDay++
      }
    })

    return { present, absent, late, halfDay, onLeave, total: roster.length }
  }, [roster, holidays, leaves, date])

  // Filtered Roster
  const filteredRoster = useMemo(() => {
    return (roster || []).filter((row) => {
      const employee = row?.employee
      const attendance = row?.attendance
      if (!employee) return false

      if (deptFilter !== 'ALL') {
        const empDept = employee.department?.id || employee.department
        if (Number(empDept) !== Number(deptFilter)) return false
      }
      if (statusFilter !== 'ALL') {
        const status = attendance?.status || 'NOT_MARKED'
        if (status !== statusFilter) return false
      }
      if (search.trim()) {
        const q = search.toLowerCase()
        const text = [
          employee.display_name,
          employee.employee_id,
          employee.username,
          employee.department?.name,
        ].filter(Boolean).join(' ').toLowerCase()
        if (!text.includes(q)) return false
      }
      return true
    })
  }, [roster, deptFilter, statusFilter, search])

  const hasActiveFilters = Boolean(search || deptFilter !== 'ALL' || statusFilter !== 'ALL')
  const resetFilters = () => {
    setSearch('')
    setDeptFilter('ALL')
    setStatusFilter('ALL')
  }

  // Open Edit / Adjust Individual Attendance Modal
  const openEditModal = (row) => {
    setEditModalData(row)
    setEditForm({
      status: row.attendance?.status || 'PRESENT',
      check_in: row.attendance?.check_in ? formatTime24(row.attendance.check_in) : '09:00',
      check_out: row.attendance?.check_out ? formatTime24(row.attendance.check_out) : '18:00',
      remarks: row.attendance?.notes || row.attendance?.remarks || '',
    })
  }

  const saveIndividualEdit = async (e) => {
    e?.preventDefault?.()
    if (!editModalData) return
    if (isMonthLocked) {
      setRosterError('Attendance records for this month are locked by payroll.')
      return
    }

    setEditSaving(true)
    setRosterError('')
    try {
      const checkInIso = editForm.check_in ? `${date}T${editForm.check_in}:00+05:30` : null
      let checkOutIso = null
      if (editForm.check_out) {
        let outDate = date
        if (editForm.check_in && editForm.check_out < editForm.check_in) {
          const d = new Date(`${date}T00:00:00Z`)
          d.setUTCDate(d.getUTCDate() + 1)
          outDate = d.toISOString().slice(0, 10)
        }
        checkOutIso = `${outDate}T${editForm.check_out}:00+05:30`
      }

      const payload = {
        status: editForm.status,
        check_in: checkInIso,
        check_out: checkOutIso,
        notes: editForm.remarks.trim(),
      }

      if (editModalData.attendance?.id) {
        await hrService.updateAttendance(editModalData.attendance.id, payload)
      } else {
        await hrService.markAttendance({
          ...payload,
          user: editModalData.employee.id,
          company: editModalData.employee.primary_company || activeCompanyId,
          date,
        })
      }

      logAudit({
        module: 'HRMS',
        entity_type: 'Attendance',
        entity_id: `Emp #${editModalData.employee.id} (${date})`,
        action: 'UPDATE',
        description: `Adjusted attendance to ${editForm.status} (${editForm.check_in} - ${editForm.check_out}) for ${editModalData.employee.display_name}`,
        user,
      })

      setSuccessMsg(`Attendance updated for ${editModalData.employee.display_name}.`)
      setEditModalData(null)
      await loadRoster(date)
    } catch (err) {
      setRosterError(getErrorMessage(err))
    } finally {
      setEditSaving(false)
    }
  }

  const exportRosterCSV = () => {
    const headers = ['Date', 'Employee ID', 'Employee Name', 'Department', 'Shift', 'Company', 'Status', 'Check-In', 'Check-Out', 'Working Hours']
    const rows = filteredRoster.map(({ employee, attendance }) => [
      date,
      employee.employee_id || '—',
      `"${employee.display_name || ''}"`,
      `"${employee.department?.name || 'General'}"`,
      `"${employee.shift?.name || 'Standard'}"`,
      employee.company?.code || companyDisplayName(employee.primary_company) || '—',
      attendance?.status || 'NOT_MARKED',
      timeOf(attendance?.check_in),
      timeOf(attendance?.check_out),
      attendance?.working_hours || 0,
    ])
    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map((r) => r.join(','))].join('\n')
    const encodedUri = encodeURI(csvContent)
    const link = document.createElement('a')
    link.setAttribute('href', encodedUri)
    link.setAttribute('download', `Attendance_Roster_${date}.csv`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const canCheckIn = !myToday || !myToday.check_in
  const canCheckOut = myToday && myToday.check_in && !myToday.check_out

  return (
    <div className="hr-page">
      <PageHeader
        breadcrumbs={[
          { label: 'HRMS', to: '/hrms' },
          { label: 'Attendance' }
        ]}
        title="Attendance &amp; Roster"
        subtitle="Real-time check-in logs, biometric punches, daily team roster, working hours, and monthly calendars."
        primaryAction={
          canManageTeam
            ? {
                label: '📥 Export Roster CSV',
                onClick: exportRosterCSV,
                variant: 'secondary',
              }
            : undefined
        }
      />

      {/* 5 KPI SUMMARY CARDS */}
      <div className="hr-kpis-grid" style={{ marginBottom: 20 }}>
        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">Present Today</span>
            <span style={{ fontSize: 18 }}>🟢</span>
          </div>
          <div className="hr-kpi-val" style={{ color: '#16a34a' }}>{kpis.present}</div>
          <div className="hr-kpi-sub">
            {kpis.total > 0 ? `${Math.round((kpis.present / kpis.total) * 100)}% attendance` : '0 marked'}
          </div>
        </div>

        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">Absent</span>
            <span style={{ fontSize: 18 }}>🔴</span>
          </div>
          <div className="hr-kpi-val" style={{ color: '#dc2626' }}>{kpis.absent}</div>
          <div className="hr-kpi-sub">Unplanned absence</div>
        </div>

        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">Late Arrivals</span>
            <span style={{ fontSize: 18 }}>🟡</span>
          </div>
          <div className="hr-kpi-val" style={{ color: '#d97706' }}>{kpis.late}</div>
          <div className="hr-kpi-sub">Beyond shift grace time</div>
        </div>

        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">Half-Day</span>
            <span style={{ fontSize: 18 }}>🟠</span>
          </div>
          <div className="hr-kpi-val" style={{ color: '#ea580c' }}>{kpis.halfDay}</div>
          <div className="hr-kpi-sub">&lt; 5 hours logged</div>
        </div>

        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">On Leave</span>
            <span style={{ fontSize: 18 }}>🔵</span>
          </div>
          <div className="hr-kpi-val" style={{ color: '#2563eb' }}>{kpis.onLeave}</div>
          <div className="hr-kpi-sub">Approved leave roster</div>
        </div>
      </div>

      {myError && <Alert type="error">{myError}</Alert>}
      {successMsg && (
        <Alert type="success" message={successMsg} onDismiss={() => setSuccessMsg('')} />
      )}

      {isMonthLocked && (
        <div
          style={{
            background: '#fffbeb',
            border: '1px solid #fde68a',
            padding: '12px 16px',
            borderRadius: 8,
            color: '#92400e',
            fontWeight: 600,
            fontSize: 13,
            marginBottom: 16,
            display: 'flex',
            alignItems: 'center',
            gap: 10,
          }}
        >
          <span>🔒 Payroll Locked:</span>
          <span>Attendance records for this month are locked because payroll has been processed/approved. Edits are disabled.</span>
        </div>
      )}

      {/* TOP LEVEL NAVIGATION TABS */}
      <div className="hr-tabs" style={{ marginBottom: 20 }}>
        <button
          type="button"
          className={activeTab === 'roster' ? 'hr-tab active' : 'hr-tab'}
          onClick={() => setActiveTab('roster')}
        >
          Daily Roster &amp; Punch
        </button>
        <button
          type="button"
          className={activeTab === 'calendar' ? 'hr-tab active' : 'hr-tab'}
          onClick={() => setActiveTab('calendar')}
        >
          Monthly Summary &amp; Matrix
        </button>
        <button
          type="button"
          className={activeTab === 'regularization' ? 'hr-tab active' : 'hr-tab'}
          onClick={() => setActiveTab('regularization')}
        >
          Regularization Requests ({regularizations.filter((r) => r.status === 'PENDING').length})
        </button>
      </div>

      {/* TAB 1: DAILY ROSTER & SELF CHECK-IN */}
      {activeTab === 'roster' && (
        <>
          <div className="hr-checkin-card">
            <div className="hr-checkin-status">
              <strong>
                {myToday
                  ? `Today's Status: ${STATUS_LABEL[myToday.status] || myToday.status}`
                  : 'You have not checked in today'}
              </strong>

              <span>{todayStr()}</span>

              <div className="hr-checkin-times">
                <div>
                  <span>Check-in</span>
                  <strong>{timeOf(myToday?.check_in)}</strong>
                </div>
                <div>
                  <span>Check-out</span>
                  <strong>{timeOf(myToday?.check_out)}</strong>
                </div>
                {myToday?.working_hours != null && (
                  <div>
                    <span>Working hours</span>
                    <strong>{myToday.working_hours} hrs</strong>
                  </div>
                )}
              </div>
            </div>

            <div className="hr-checkin-actions">
              <Button
                onClick={doCheckIn}
                disabled={!canCheckIn || busy || isMonthLocked}
                loading={busy && canCheckIn}
                loadingText="Checking in..."
              >
                Punch In
              </Button>

              <Button
                variant="secondary"
                onClick={doCheckOut}
                disabled={!canCheckOut || busy || isMonthLocked}
                loading={busy && canCheckOut}
                loadingText="Checking out..."
              >
                Punch Out
              </Button>
            </div>
          </div>

          {canManageTeam && (
            <div className="hr-table-card" style={{ marginTop: 20 }}>
              {/* TOOLBAR */}
              <div className="hr-toolbar">
                <div className="hr-search-box">
                  <span className="hr-search-icon">🔍</span>
                  <input
                    type="text"
                    placeholder="Search employee by name, ID..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                  />
                </div>

                <div className="hr-filter-item">
                  <input
                    type="date"
                    className="company-select"
                    style={{ padding: '6px 10px', height: 36 }}
                    value={date}
                    onChange={(event) => setDate(event.target.value)}
                  />
                </div>

                <div className="hr-filter-item">
                  <select
                    value={deptFilter}
                    onChange={(e) => setDeptFilter(e.target.value)}
                  >
                    <option value="ALL">All Departments</option>
                    {departments.map((d) => (
                      <option key={d.id} value={d.id}>
                        {d.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="hr-filter-item">
                  <select
                    value={statusFilter}
                    onChange={(e) => setStatusFilter(e.target.value)}
                  >
                    <option value="ALL">All Statuses</option>
                    {STATUS_OPTIONS.map(([val, label]) => (
                      <option key={val} value={val}>
                        {label}
                      </option>
                    ))}
                  </select>
                </div>

                {hasActiveFilters && (
                  <button
                    type="button"
                    className="hr-clear-filter"
                    onClick={resetFilters}
                  >
                    ✕ Clear filters
                  </button>
                )}

                <div className="hr-toolbar-actions">
                  <Button
                    variant="secondary"
                    onClick={() => setBulkModalOpen(true)}
                    disabled={isMonthLocked}
                  >
                    ⚡ Bulk Mark
                  </Button>
                </div>
              </div>

              {rosterError && (
                <div style={{ padding: '12px 16px' }}>
                  <Alert type="error">{rosterError}</Alert>
                </div>
              )}

              {/* ROSTER TABLE */}
              <div className="hr-table-scroll">
                <table className="hr-table">
                  <thead>
                    <tr>
                      <th>Employee</th>
                      <th>Dept &amp; Shift</th>
                      <th>Company</th>
                      <th>Status</th>
                      <th>Check-in</th>
                      <th>Check-out</th>
                      <th>Hours</th>
                      <th>Quick Set</th>
                      <th style={{ textAlign: 'right' }}>Actions</th>
                    </tr>
                  </thead>

                  <tbody>
                    {rosterLoading && (
                      <tr>
                        <td colSpan="9">
                          <div className="hr-skeleton-loader">
                            <div className="hr-skeleton-row" style={{ width: '100%', height: 28 }} />
                            <div className="hr-skeleton-row" style={{ width: '92%' }} />
                            <div className="hr-skeleton-row" style={{ width: '96%' }} />
                          </div>
                        </td>
                      </tr>
                    )}

                    {!rosterLoading &&
                      filteredRoster.map((row) => {
                        const { employee, attendance } = row
                        const contextBadge = getContextualDayBadge(employee, date)

                        const statusVal = attendance?.status || 'NOT_MARKED'
                        const badgeClass =
                          statusVal === 'PRESENT'
                            ? 'present'
                            : statusVal === 'ABSENT'
                            ? 'absent'
                            : statusVal === 'LATE'
                            ? 'late'
                            : statusVal === 'HALF_DAY'
                            ? 'half-day'
                            : statusVal === 'LEAVE'
                            ? 'on-leave'
                            : 'neutral'

                        return (
                          <tr key={employee.id}>
                            <td>
                              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                                <div className="hr-emp-avatar" style={{ width: 34, height: 34, fontSize: 12 }}>
                                  {(employee.first_name?.[0] || employee.username?.[0] || 'E').toUpperCase()}
                                </div>
                                <div>
                                  <div style={{ fontWeight: 700, color: '#0f172a', fontSize: 13 }}>
                                    {employee.display_name}
                                  </div>
                                  <div style={{ fontSize: 11, color: '#64748b' }}>
                                    {employee.employee_id || employee.username}
                                  </div>
                                </div>
                              </div>
                            </td>

                            <td>
                              <div style={{ fontWeight: 600, color: '#1e293b' }}>
                                {employee.department?.name || employee.department || 'General'}
                              </div>
                              <div style={{ fontSize: 11, color: '#64748b' }}>
                                {employee.shift_details?.name || employee.shift_name || employee.shift?.name || 'Standard Day'}
                              </div>
                            </td>

                            <td>
                              {employee.company || employee.primary_company ? (
                                <span className="company-code" style={{ fontSize: 11 }}>
                                  {employee.company?.code || companyDisplayName(employee.primary_company)}
                                </span>
                              ) : (
                                '—'
                              )}
                            </td>

                            <td>
                              {contextBadge ? (
                                <span
                                  style={{
                                    background: contextBadge.tone,
                                    color: contextBadge.text,
                                    padding: '3px 8px',
                                    borderRadius: 999,
                                    fontSize: 11,
                                    fontWeight: 750,
                                  }}
                                >
                                  {contextBadge.label}
                                </span>
                              ) : (
                                <span className={`hr-badge ${badgeClass}`}>
                                  {STATUS_LABEL[statusVal] || statusVal}
                                </span>
                              )}
                            </td>

                            <td style={{ fontWeight: 600 }}>{timeOf(attendance?.check_in)}</td>
                            <td style={{ fontWeight: 600 }}>{timeOf(attendance?.check_out)}</td>
                            <td style={{ fontSize: 12, fontWeight: 700, color: '#475569' }}>
                              {attendance?.working_hours != null ? `${attendance.working_hours} hrs` : '—'}
                            </td>

                            <td>
                              <select
                                className="company-select"
                                style={{ fontSize: 12, padding: '4px 8px', height: 30 }}
                                value={attendance?.status || ''}
                                disabled={isMonthLocked}
                                onChange={(event) => {
                                  if (event.target.value) {
                                    markRosterStatus(employee.id, event.target.value)
                                  }
                                }}
                              >
                                <option value="">Quick mark...</option>
                                {STATUS_OPTIONS.map(([value, label]) => (
                                  <option key={value} value={value}>
                                    {label}
                                  </option>
                                ))}
                              </select>
                            </td>

                            <td style={{ textAlign: 'right' }}>
                              <button
                                type="button"
                                className="company-link"
                                onClick={() => openEditModal(row)}
                                disabled={isMonthLocked}
                              >
                                Adjust
                              </button>
                            </td>
                          </tr>
                        )
                      })}

                    {!rosterLoading && filteredRoster.length === 0 && (
                      <tr>
                        <td colSpan="9">
                          <div className="hr-empty-state">
                            <div className="hr-empty-icon">📅</div>
                            <div className="hr-empty-title">No roster records found</div>
                            <div className="hr-empty-desc">
                              {roster.length === 0
                                ? `No employees active in the roster for date ${date}.`
                                : 'No employees match the selected department or status filters.'}
                            </div>
                            {hasActiveFilters && (
                              <Button variant="secondary" style={{ marginTop: 12 }} onClick={resetFilters}>
                                Clear filters
                              </Button>
                            )}
                          </div>
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}

      {/* TAB 2: MONTHLY CALENDAR & EMPLOYEE SUMMARY */}
      {activeTab === 'calendar' && (
        <div className="hr-table-card">
          <div className="hr-toolbar">
            <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
              <div className="hr-filter-item">
                <input
                  type="month"
                  className="company-select"
                  style={{ height: 36 }}
                  value={selectedMonth}
                  onChange={(e) => setSelectedMonth(e.target.value)}
                />
              </div>

              {monthlyViewMode === 'calendar' && (
                <div className="hr-filter-item">
                  <select
                    className="company-select"
                    style={{ height: 36 }}
                    value={selectedEmpId}
                    onChange={(e) => setSelectedEmpId(e.target.value)}
                  >
                    {roster.map(({ employee }) => (
                      <option key={employee.id} value={employee.id}>
                        {employee.display_name} ({employee.employee_id || employee.username})
                      </option>
                    ))}
                  </select>
                </div>
              )}
            </div>

            <div className="hr-toolbar-actions">
              <div className="hr-view-toggle">
                <button
                  type="button"
                  className={`hr-view-toggle-btn ${monthlyViewMode === 'matrix' ? 'active' : ''}`}
                  onClick={() => setMonthlyViewMode('matrix')}
                >
                  📊 Team Grid (Employee x Day)
                </button>
                <button
                  type="button"
                  className={`hr-view-toggle-btn ${monthlyViewMode === 'calendar' ? 'active' : ''}`}
                  onClick={() => setMonthlyViewMode('calendar')}
                >
                  🗓️ Individual Calendar
                </button>
              </div>
            </div>
          </div>

          {/* VIEW A: TEAM GRID (EMPLOYEE x DAY MATRIX) */}
          {monthlyViewMode === 'matrix' && (
            <div style={{ padding: '0 0 16px 0' }}>
              <div className="hr-matrix-scroll">
                <table className="hr-matrix-table">
                  <thead>
                    <tr>
                      <th className="hr-matrix-sticky-col">Employee</th>
                      {calendarDays.map((dayStr) => {
                        const dayNum = parseInt(dayStr.slice(8), 10)
                        return (
                          <th key={dayStr} title={dayStr}>
                            {dayNum}
                          </th>
                        )
                      })}
                      <th>Present</th>
                      <th>Absent</th>
                    </tr>
                  </thead>
                  <tbody>
                    {roster.map(({ employee }) => {
                      const empMonthRecs = monthAttendanceRecords.filter(
                        (r) => Number(r.user) === Number(employee.id)
                      )
                      const presentCount = empMonthRecs.filter((r) => ['PRESENT', 'LATE', 'WFH', 'EARLY_EXIT'].includes(r.status)).length
                      const absentCount = empMonthRecs.filter((r) => ['ABSENT', 'MISSING_PUNCH'].includes(r.status)).length

                      return (
                        <tr key={employee.id}>
                          <td className="hr-matrix-sticky-col">
                            <div>{employee.display_name}</div>
                            <div style={{ fontSize: 10, color: '#64748b' }}>{employee.employee_id}</div>
                          </td>

                          {calendarDays.map((dayStr) => {
                            const rec = empMonthRecs.find((r) => r.date === dayStr)
                            const isWeekend = new Date(`${dayStr}T12:00:00Z`).getUTCDay() === 0

                            let code = '—'
                            if (rec?.status === 'PRESENT') code = 'P'
                            else if (rec?.status === 'ABSENT') code = 'A'
                            else if (rec?.status === 'LATE') code = 'L'
                            else if (rec?.status === 'HALF_DAY') code = 'HD'
                            else if (rec?.status === 'LEAVE') code = 'LV'
                            else if (rec?.status === 'HOLIDAY') code = 'H'
                            else if (rec?.status === 'WFH') code = 'W'
                            else if (rec?.status === 'EARLY_EXIT') code = 'EE'
                            else if (rec?.status === 'MISSING_PUNCH') code = 'MP'
                            else if (rec?.status === 'WEEKLY_OFF' || isWeekend) code = 'WO'

                            return (
                              <td key={dayStr}>
                                {code !== '—' ? (
                                  <span className={`hr-matrix-pill ${code}`}>{code}</span>
                                ) : (
                                  <span style={{ color: '#cbd5e1' }}>&middot;</span>
                                )}
                              </td>
                            )
                          })}

                          <td style={{ fontWeight: 700, color: '#16a34a' }}>{presentCount}</td>
                          <td style={{ fontWeight: 700, color: '#dc2626' }}>{absentCount}</td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              {/* COLOR-CODED STATUS LEGEND */}
              <div style={{ padding: '0 16px' }}>
                <div className="hr-legend-bar">
                  <div className="hr-legend-item">
                    <span className="hr-matrix-pill P">P</span>
                    <span>Present</span>
                  </div>
                  <div className="hr-legend-item">
                    <span className="hr-matrix-pill A">A</span>
                    <span>Absent</span>
                  </div>
                  <div className="hr-legend-item">
                    <span className="hr-matrix-pill L">L</span>
                    <span>Late Arrival</span>
                  </div>
                  <div className="hr-legend-item">
                    <span className="hr-matrix-pill HD">HD</span>
                    <span>Half Day</span>
                  </div>
                  <div className="hr-legend-item">
                    <span className="hr-matrix-pill LV">LV</span>
                    <span>On Leave</span>
                  </div>
                  <div className="hr-legend-item">
                    <span className="hr-matrix-pill H">H</span>
                    <span>Holiday</span>
                  </div>
                  <div className="hr-legend-item">
                    <span className="hr-matrix-pill WO">WO</span>
                    <span>Weekly Off (Sun)</span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* VIEW B: INDIVIDUAL EMPLOYEE CALENDAR */}
          {monthlyViewMode === 'calendar' && (
            <div style={{ padding: 18 }}>
              {/* SUMMARY METRICS */}
              <div className="hr-kpis-grid" style={{ marginBottom: 18 }}>
                <div className="hr-kpi-link">
                  <div className="hr-kpi-head"><span className="hr-kpi-title">Present Days</span><span>🟢</span></div>
                  <div className="hr-kpi-val" style={{ color: '#16a34a' }}>{employeeMonthSummary.present}</div>
                </div>
                <div className="hr-kpi-link">
                  <div className="hr-kpi-head"><span className="hr-kpi-title">Late Marks</span><span>🟡</span></div>
                  <div className="hr-kpi-val" style={{ color: '#d97706' }}>{employeeMonthSummary.late}</div>
                </div>
                <div className="hr-kpi-link">
                  <div className="hr-kpi-head"><span className="hr-kpi-title">Half Days</span><span>🟠</span></div>
                  <div className="hr-kpi-val" style={{ color: '#ea580c' }}>{employeeMonthSummary.halfDay}</div>
                </div>
                <div className="hr-kpi-link">
                  <div className="hr-kpi-head"><span className="hr-kpi-title">Absent / LOP</span><span>🔴</span></div>
                  <div className="hr-kpi-val" style={{ color: '#dc2626' }}>{employeeMonthSummary.absent}</div>
                </div>
              </div>

              {/* 7-COL CALENDAR GRID */}
              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(7, 1fr)',
                  gap: 10,
                }}
              >
                {calendarDays.map((dayStr) => {
                  const dayNum = parseInt(dayStr.slice(8), 10)
                  const rec = monthAttendanceRecords.find(
                    (r) => Number(r.user) === Number(selectedEmpId) && r.date === dayStr
                  )
                  const isWeekend = new Date(dayStr).getDay() === 0

                  return (
                    <div
                      key={dayStr}
                      style={{
                        border: '1px solid #e2e8f0',
                        borderRadius: 8,
                        padding: 10,
                        background: rec?.status ? '#f8fafc' : isWeekend ? '#f1f5f9' : '#ffffff',
                        minHeight: 72,
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span style={{ fontSize: 12, fontWeight: 700, color: '#475569' }}>
                          Day {dayNum}
                        </span>
                        {isWeekend && <span style={{ fontSize: 10, color: '#94a3b8' }}>Sun</span>}
                      </div>

                      <div style={{ marginTop: 8 }}>
                        {rec ? (
                          <span
                            className={`hr-badge ${
                              rec.status === 'PRESENT'
                                ? 'present'
                                : rec.status === 'ABSENT'
                                ? 'absent'
                                : rec.status === 'LATE'
                                ? 'late'
                                : rec.status === 'HALF_DAY'
                                ? 'half-day'
                                : 'neutral'
                            }`}
                            style={{ fontSize: 10, padding: '2px 6px' }}
                          >
                            {STATUS_LABEL[rec.status] || rec.status}
                          </span>
                        ) : isWeekend ? (
                          <span style={{ fontSize: 11, color: '#64748b', fontStyle: 'italic' }}>
                            Weekly Off
                          </span>
                        ) : (
                          <span style={{ fontSize: 11, color: '#94a3b8' }}>—</span>
                        )}
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: REGULARIZATION REQUESTS */}
      {activeTab === 'regularization' && (
        <section className="company-panel">
          <div className="company-toolbar">
            <div>
              <h2>Attendance Regularization</h2>
              <p>Submit and process requests for missed punches or duty on tour</p>
            </div>

            <Button onClick={() => setRegModalOpen(true)}>
              + Request Regularization
            </Button>
          </div>

          <div className="company-table-wrap">
            <table className="company-table">
              <thead>
                <tr>
                  <th>Request ID</th>
                  <th>Employee</th>
                  <th>Date</th>
                  <th>Requested Timing</th>
                  <th>Reason</th>
                  <th>Status</th>
                  {canManageTeam && <th>Decision</th>}
                </tr>
              </thead>

              <tbody>
                {regularizations.length === 0 ? (
                  <tr>
                    <td colSpan={canManageTeam ? 7 : 6} className="company-empty">
                      No attendance regularization requests found.
                    </td>
                  </tr>
                ) : (
                  regularizations.map((req) => (
                    <tr key={req.id}>
                      <td><span className="company-code">REG-{req.id}</span></td>
                      <td>
                        <strong>{req.employee_name || req.user_name || 'Employee'}</strong>
                        <div style={{ fontSize: 11, color: '#6d859a' }}>{req.employee_code || `EMP-${req.user}`}</div>
                      </td>
                      <td><strong>{req.date}</strong></td>
                      <td>{String(req.check_in || '').slice(0, 5)} &ndash; {String(req.check_out || '').slice(0, 5)}</td>
                      <td>{req.reason}</td>
                      <td>
                        <span
                          className={`company-status ${
                            req.status === 'APPROVED'
                              ? 'active'
                              : req.status === 'REJECTED'
                              ? 'inactive'
                              : ''
                          }`}
                          style={{
                            background: req.status === 'PENDING' ? '#fef3c7' : undefined,
                            color: req.status === 'PENDING' ? '#b45309' : undefined,
                          }}
                        >
                          {req.status}
                        </span>
                      </td>

                      {canManageTeam && (
                        <td className="company-actions">
                          {req.status === 'PENDING' ? (
                            <>
                              <button
                                type="button"
                                className="company-link"
                                onClick={() => decideRegularization(req.id, 'APPROVED')}
                                disabled={isMonthLocked}
                              >
                                Approve
                              </button>
                              <button
                                type="button"
                                className="company-link danger"
                                onClick={() => decideRegularization(req.id, 'REJECTED')}
                                disabled={isMonthLocked}
                              >
                                Reject
                              </button>
                            </>
                          ) : (
                            <span style={{ fontSize: 11, color: '#64748b' }}>
                              Processed by {req.actioned_by_name || req.decided_by || 'Admin'}
                            </span>
                          )}
                        </td>
                      )}
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* BULK MARK MODAL */}
      {bulkModalOpen && (
        <Modal
          title={`Bulk Mark Attendance for ${date}`}
          onClose={() => setBulkModalOpen(false)}
          footer={
            <>
              <Button variant="secondary" onClick={() => setBulkModalOpen(false)}>
                Cancel
              </Button>
              <Button loading={bulkSaving} onClick={handleBulkMark}>
                Apply to Roster
              </Button>
            </>
          }
        >
          <div className="company-form-grid">
            <div className="field">
              <label className="field-label">Status to Mark</label>
              <select
                className="field-input"
                value={bulkStatus}
                onChange={(e) => setBulkStatus(e.target.value)}
              >
                {STATUS_OPTIONS.map(([val, label]) => (
                  <option key={val} value={val}>
                    {label}
                  </option>
                ))}
              </select>
            </div>

            <div className="field">
              <label className="field-label">Company Filter</label>
              <select
                className="field-input"
                value={bulkCompany}
                onChange={(e) => setBulkCompany(e.target.value)}
              >
                <option value="ALL">All Companies</option>
                {scopedCompanies.map((cId) => (
                  <option key={cId} value={cId}>
                    Company #{cId}
                  </option>
                ))}
              </select>
            </div>

            <div className="field" style={{ gridColumn: 'span 2', display: 'flex', alignItems: 'center', gap: 10, marginTop: 8 }}>
              <input
                type="checkbox"
                id="bulkOverwrite"
                checked={bulkOverwrite}
                onChange={(e) => setBulkOverwrite(e.target.checked)}
                style={{ width: 18, height: 18 }}
              />
              <label htmlFor="bulkOverwrite" style={{ fontSize: 13, color: '#173b59', cursor: 'pointer', fontWeight: 600 }}>
                Overwrite already marked employees (default only marks un-marked)
              </label>
            </div>
          </div>
        </Modal>
      )}

      {/* REGULARIZATION REQUEST MODAL */}
      {regModalOpen && (
        <Modal
          title="Submit Attendance Regularization Request"
          onClose={() => setRegModalOpen(false)}
          footer={
            <>
              <Button variant="secondary" onClick={() => setRegModalOpen(false)}>
                Cancel
              </Button>
              <Button onClick={submitRegularization}>
                Submit Request
              </Button>
            </>
          }
        >
          <form onSubmit={submitRegularization}>
            <div className="company-form-grid">
              <div className="field">
                <label className="field-label">Date</label>
                <input
                  type="date"
                  className="field-input"
                  value={regForm.date}
                  onChange={(e) => setRegForm({ ...regForm, date: e.target.value })}
                  required
                />
              </div>

              <div className="field">
                <label className="field-label">Check-in Time</label>
                <input
                  type="time"
                  className="field-input"
                  value={regForm.check_in}
                  onChange={(e) => setRegForm({ ...regForm, check_in: e.target.value })}
                  required
                />
              </div>

              <div className="field">
                <label className="field-label">Check-out Time</label>
                <input
                  type="time"
                  className="field-input"
                  value={regForm.check_out}
                  onChange={(e) => setRegForm({ ...regForm, check_out: e.target.value })}
                  required
                />
              </div>

              <div className="field" style={{ gridColumn: 'span 2' }}>
                <label className="field-label">Reason for Missing Punch</label>
                <textarea
                  className="field-input"
                  rows={3}
                  placeholder="Explain why biometric/app punch was missed (e.g. client visit, power issue)..."
                  value={regForm.reason}
                  onChange={(e) => setRegForm({ ...regForm, reason: e.target.value })}
                  required
                />
              </div>
            </div>
          </form>
        </Modal>
      )}

      {/* EDIT / ADJUST INDIVIDUAL ATTENDANCE MODAL */}
      {editModalData && (
        <Modal
          title={`Adjust Attendance: ${editModalData.employee.display_name}`}
          onClose={() => setEditModalData(null)}
          footer={
            <>
              <Button variant="secondary" onClick={() => setEditModalData(null)}>
                Cancel
              </Button>
              <Button loading={editSaving} onClick={saveIndividualEdit}>
                Save Adjustment
              </Button>
            </>
          }
        >
          <form onSubmit={saveIndividualEdit}>
            <div style={{ marginBottom: 14, padding: '10px 14px', background: '#f8fafc', borderRadius: 8, border: '1px solid #e2e8f0', fontSize: 13 }}>
              <div><strong>Employee:</strong> {editModalData.employee.display_name} ({editModalData.employee.employee_id || editModalData.employee.username})</div>
              <div style={{ color: '#64748b', fontSize: 12, marginTop: 4 }}>
                <strong>Date:</strong> {date} &middot; <strong>Shift:</strong> {editModalData.employee.shift?.name || 'Standard'}
              </div>
            </div>

            <div className="company-form-grid">
              <div className="field">
                <label className="field-label">Attendance Status</label>
                <select
                  className="field-input"
                  value={editForm.status}
                  onChange={(e) => setEditForm({ ...editForm, status: e.target.value })}
                >
                  {STATUS_OPTIONS.map(([val, label]) => (
                    <option key={val} value={val}>
                      {label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="field">
                <label className="field-label">Check-in Time</label>
                <input
                  type="time"
                  className="field-input"
                  value={editForm.check_in}
                  onChange={(e) => setEditForm({ ...editForm, check_in: e.target.value })}
                />
              </div>

              <div className="field">
                <label className="field-label">Check-out Time</label>
                <input
                  type="time"
                  className="field-input"
                  value={editForm.check_out}
                  onChange={(e) => setEditForm({ ...editForm, check_out: e.target.value })}
                />
              </div>

              <div className="field" style={{ gridColumn: 'span 2' }}>
                <label className="field-label">Adjustment Reason / Notes</label>
                <textarea
                  className="field-input"
                  rows={2}
                  placeholder="Reason for manual adjustment (e.g. Approved regularization, manual biometric sync)..."
                  value={editForm.remarks}
                  onChange={(e) => setEditForm({ ...editForm, remarks: e.target.value })}
                />
              </div>
            </div>
          </form>
        </Modal>
      )}
    </div>
  )
}