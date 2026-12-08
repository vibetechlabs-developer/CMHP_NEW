import api from '../../api/axios'
import { getScopedCompanyId } from '../../utils/companyScope'

function getCompanyId() {
  const companyId = getScopedCompanyId()
  if (!companyId) {
    throw new Error('No active company is selected.')
  }
  return Number(companyId)
}

const hrmsBase = (cid) => `/v1/companies/${cid}/hrms`
const unpackList = (res) => (Array.isArray(res.data) ? res.data : res.data?.results || [])

export const hrService = {
  // =========================================================================
  // COMPANIES & DEPARTMENTS (REAL BACKEND)
  // =========================================================================
  async getCompanies() {
    const res = await api.get('/v1/companies/mine/')
    const list = res.data?.companies || unpackList(res)
    const normalized = list.map((c) => ({
      ...c,
      name: c.display_name || c.legal_name || c.code || `Company #${c.id}`,
    }))
    return { data: normalized }
  },

  async getDepartments() {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/departments/`)
    return { data: unpackList(res) }
  },

  async createDepartment(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/departments/`, payload)
    return { data: res.data }
  },

  async updateDepartment(id, payload) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/departments/${id}/`, payload)
    return { data: res.data }
  },

  async deleteDepartment(id) {
    const cid = getCompanyId()
    const res = await api.delete(`${hrmsBase(cid)}/departments/${id}/`)
    return { data: res.data }
  },

  // =========================================================================
  // MY PROFILE & SETTINGS
  // =========================================================================
  async getMyProfile() {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/my-profile/`)
    return { data: res.data }
  },

  async getSettings() {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/settings/`)
    return { data: res.data }
  },

  async updateSettings(payload) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/settings/`, payload)
    return { data: res.data }
  },

  // =========================================================================
  // EMPLOYEES
  // =========================================================================
  async getEmployees(_scopedCompanyIds, params = {}) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/employees/`, { params })
    return { data: unpackList(res) }
  },

  async getEmployee(id) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/employees/${id}/`)
    return { data: res.data }
  },

  async createEmployee(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/employees/`, payload)
    return { data: res.data }
  },

  async updateEmployee(id, payload) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/employees/${id}/`, payload)
    return { data: res.data }
  },

  async deactivateEmployee(id) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/employees/${id}/deactivate/`)
    return { data: res.data }
  },

  async reactivateEmployee(id) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/employees/${id}/activate/`)
    return { data: res.data }
  },

  async deleteEmployee(id) {
    const cid = getCompanyId()
    const res = await api.delete(`${hrmsBase(cid)}/employees/${id}/`)
    return { data: res.data }
  },

  // =========================================================================
  // DESIGNATIONS
  // =========================================================================
  async getDesignations(_scopedCompanyIds) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/designations/`)
    return { data: unpackList(res) }
  },

  async createDesignation(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/designations/`, payload)
    return { data: res.data }
  },

  async updateDesignation(id, payload) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/designations/${id}/`, payload)
    return { data: res.data }
  },

  async deactivateDesignation(id) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/designations/${id}/`, { is_active: false })
    return { data: res.data }
  },

  async reactivateDesignation(id) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/designations/${id}/`, { is_active: true })
    return { data: res.data }
  },

  async deleteDesignation(id) {
    const cid = getCompanyId()
    const res = await api.delete(`${hrmsBase(cid)}/designations/${id}/`)
    return { data: res.data }
  },

  // =========================================================================
  // SHIFTS & SHIFT ASSIGNMENTS
  // =========================================================================
  async getShifts(_scopedCompanyIds) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/shifts/`)
    return { data: unpackList(res) }
  },

  async createShift(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/shifts/`, payload)
    return { data: res.data }
  },

  async updateShift(id, payload) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/shifts/${id}/`, payload)
    return { data: res.data }
  },

  async deactivateShift(id) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/shifts/${id}/`, { is_active: false })
    return { data: res.data }
  },

  async reactivateShift(id) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/shifts/${id}/`, { is_active: true })
    return { data: res.data }
  },

  async deleteShift(id) {
    const cid = getCompanyId()
    const res = await api.delete(`${hrmsBase(cid)}/shifts/${id}/`)
    return { data: res.data }
  },

  async getShiftAssignments(userId = null) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/shift-assignments/`, {
      params: userId ? { user: userId } : {},
    })
    return { data: unpackList(res) }
  },

  async createShiftAssignment(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/shift-assignments/`, payload)
    return { data: res.data }
  },

  async bulkAssignShift(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/shifts/bulk-assign/`, payload)
    return { data: res.data }
  },

  // =========================================================================
  // HOLIDAYS
  // =========================================================================
  async getHolidays(_scopedCompanyIds) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/holidays/`)
    return { data: unpackList(res) }
  },

  async createHoliday(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/holidays/`, payload)
    return { data: res.data }
  },

  async updateHoliday(id, payload) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/holidays/${id}/`, payload)
    return { data: res.data }
  },

  async deleteHoliday(id) {
    const cid = getCompanyId()
    const res = await api.delete(`${hrmsBase(cid)}/holidays/${id}/`)
    return { data: res.data }
  },

  // =========================================================================
  // LEAVE TYPES & BALANCES
  // =========================================================================
  async getLeaveTypes(_scopedCompanyIds) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/leave-types/`)
    return { data: unpackList(res) }
  },

  async createLeaveType(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/leave-types/`, payload)
    return { data: res.data }
  },

  async updateLeaveType(id, payload) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/leave-types/${id}/`, payload)
    return { data: res.data }
  },

  async deactivateLeaveType(id) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/leave-types/${id}/`, { is_active: false })
    return { data: res.data }
  },

  async reactivateLeaveType(id) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/leave-types/${id}/`, { is_active: true })
    return { data: res.data }
  },

  async deleteLeaveType(id) {
    const cid = getCompanyId()
    const res = await api.delete(`${hrmsBase(cid)}/leave-types/${id}/`)
    return { data: res.data }
  },

  async getLeaveBalances(userId = null, year = new Date().getFullYear()) {
    const cid = getCompanyId()
    const params = { year }
    if (userId) params.user = userId
    const res = await api.get(`${hrmsBase(cid)}/leave-balances/`, { params })
    return { data: res.data }
  },

  async adjustLeaveBalance(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/leave-balances/adjust/`, payload)
    return { data: res.data }
  },

  // =========================================================================
  // ATTENDANCE & REGULARIZATIONS
  // =========================================================================
  async getMyTodayAttendance(userId) {
    const cid = getCompanyId()
    const today = new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' })
    const res = await api.get(`${hrmsBase(cid)}/attendance/`, {
      params: { user: userId, date: today },
    })
    const list = unpackList(res)
    return { data: list[0] || null }
  },

  async getMyAttendanceHistory(userId, days = 14) {
    const cid = getCompanyId()
    const to = new Date()
    const from = new Date()
    from.setDate(from.getDate() - days)
    const res = await api.get(`${hrmsBase(cid)}/attendance/`, {
      params: {
        user: userId,
        from_date: from.toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' }),
        to_date: to.toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' }),
      },
    })
    return { data: unpackList(res) }
  },

  async doCheckIn(payload) {
    const cid = getCompanyId()
    const userId = typeof payload === 'object' ? payload?.user || payload?.user_id : payload
    const res = await api.post(`${hrmsBase(cid)}/attendance/check-in/`, { user_id: userId })
    return { data: res.data }
  },

  async doCheckOut(payload) {
    const cid = getCompanyId()
    const userId = typeof payload === 'object' ? payload?.user || payload?.user_id : payload
    const res = await api.post(`${hrmsBase(cid)}/attendance/check-out/`, { user_id: userId })
    return { data: res.data }
  },

  async getAttendanceForDate(date) {
    const cid = getCompanyId()
    const [attRes, empRes] = await Promise.all([
      api.get(`${hrmsBase(cid)}/attendance/`, { params: { date } }),
      api.get(`${hrmsBase(cid)}/employees/`, { params: { active_only: 'true' } }),
    ])

    const records = unpackList(attRes)
    const employees = unpackList(empRes)

    const attMap = {}
    records.forEach((r) => {
      attMap[r.user] = r
    })

    // Include active employees eligible on `date` plus any employee who already has a record on `date`
    const roster = employees
      .filter((emp) => {
        if (attMap[emp.id]) return true
        if (emp.joining_date && emp.joining_date > date) return false
        if (emp.exit_date && emp.exit_date < date) return false
        return emp.is_active !== false
      })
      .map((emp) => ({
        employee: emp,
        attendance: attMap[emp.id] || null,
      }))

    return { data: roster }
  },

  async getAttendanceRange(from, to, userId = null) {
    const cid = getCompanyId()
    const params = { from_date: from, to_date: to }
    if (userId) params.user = userId
    const res = await api.get(`${hrmsBase(cid)}/attendance/`, { params })
    return { data: unpackList(res) }
  },

  async markAttendance(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/attendance/`, payload)
    return { data: res.data }
  },

  async bulkMarkAttendance(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/attendance/bulk-mark/`, payload)
    return { data: res.data }
  },

  async updateAttendance(id, payload) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/attendance/${id}/`, payload)
    return { data: res.data }
  },

  async removeAttendance(id) {
    const cid = getCompanyId()
    const res = await api.delete(`${hrmsBase(cid)}/attendance/${id}/`)
    return { data: res.data }
  },

  async getRegularizations(userId = null) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/attendance/regularizations/`, {
      params: userId ? { user: userId } : {},
    })
    return { data: unpackList(res) }
  },

  async createRegularization(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/attendance/regularizations/`, payload)
    return { data: res.data }
  },

  async decideRegularization(regId, decision, rejectionReason = '') {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/attendance/regularizations/${regId}/decision/`, {
      decision,
      rejection_reason: rejectionReason,
    })
    return { data: res.data }
  },

  // =========================================================================
  // LEAVE REQUESTS
  // =========================================================================
  async getMyLeaveRequests(userId) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/leave-requests/`, {
      params: { user: userId },
    })
    return { data: unpackList(res) }
  },

  async getLeaveRequests(_scopedCompanyIds, statusFilter = null) {
    const cid = getCompanyId()
    const params = {}
    if (statusFilter && statusFilter !== 'ALL') {
      params.status = statusFilter
    }
    const res = await api.get(`${hrmsBase(cid)}/leave-requests/`, { params })
    return { data: unpackList(res) }
  },

  async submitLeaveRequest(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/leave-requests/`, payload)
    return { data: res.data }
  },

  async decideLeave(leaveId, decision, rejectionReason = '') {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/leave-requests/${leaveId}/decision/`, {
      decision,
      rejection_reason: rejectionReason,
    })
    return { data: res.data }
  },

  async decideLeaveRequest(leaveId, decision, rejectionReason = '') {
    return this.decideLeave(leaveId, decision, rejectionReason)
  },

  async cancelLeaveRequest(leaveId) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/leave-requests/${leaveId}/cancel/`)
    return { data: res.data }
  },

  async removeLeaveRequest(leaveId) {
    return this.cancelLeaveRequest(leaveId)
  },

  // =========================================================================
  // SALARY STRUCTURES & PAYROLL
  // =========================================================================
  async getSalaryStructures(_scopedCompanyIds, userId = null) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/salary-structures/`, {
      params: userId ? { user: userId } : {},
    })
    return { data: unpackList(res) }
  },

  async createSalaryStructure(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/salary-structures/`, payload)
    return { data: res.data }
  },

  async updateSalaryStructure(id, payload) {
    const cid = getCompanyId()
    const res = await api.patch(`${hrmsBase(cid)}/salary-structures/${id}/`, payload)
    return { data: res.data }
  },

  async removeSalaryStructure(id) {
    const cid = getCompanyId()
    const res = await api.delete(`${hrmsBase(cid)}/salary-structures/${id}/`)
    return { data: res.data }
  },

  async getPayrollRuns(month = null) {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/payroll/runs/`, {
      params: month ? { month } : {},
    })
    return { data: unpackList(res) }
  },

  async getPayrollPreview(month, unmarkedPaid = null) {
    const cid = getCompanyId()
    const params = { month }
    if (unmarkedPaid !== null && unmarkedPaid !== undefined) {
      params.unmarked_paid = unmarkedPaid ? 'true' : 'false'
    }
    const res = await api.get(`${hrmsBase(cid)}/payroll/preview/`, { params })
    return { data: res.data }
  },

  async getPayrollRecords(month = null, userId = null) {
    const cid = getCompanyId()
    const params = {}
    if (month) params.month = month
    if (userId) params.user = userId
    const res = await api.get(`${hrmsBase(cid)}/payroll/records/`, { params })
    return { data: unpackList(res) }
  },

  async savePayrollAdjustment(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/payroll/adjustment/`, payload)
    return { data: res.data }
  },

  async processPayroll(month, unmarkedPaid = null) {
    const cid = getCompanyId()
    const body = { month }
    if (unmarkedPaid !== null && unmarkedPaid !== undefined) {
      body.unmarked_paid = Boolean(unmarkedPaid)
    }
    const res = await api.post(`${hrmsBase(cid)}/payroll/process/`, body)
    return { data: res.data }
  },

  async approvePayroll(month) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/payroll/approve/`, { month })
    return { data: res.data }
  },

  async revertPayroll(month, targetStatus = 'DRAFT') {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/payroll/revert/`, { month, target_status: targetStatus })
    return { data: res.data }
  },

  async markAllPayrollPaid(month, paymentMode = 'BANK_TRANSFER') {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/payroll/mark-all-paid/`, { month, payment_mode: paymentMode })
    return { data: res.data }
  },

  async markPayrollPaid(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/payroll/mark-paid/`, payload)
    return { data: res.data }
  },

  async markPayrollUnpaid(payload) {
    const cid = getCompanyId()
    const res = await api.post(`${hrmsBase(cid)}/payroll/mark-unpaid/`, payload)
    return { data: res.data }
  },

  // =========================================================================
  // DASHBOARD & AUDIT LOGS
  // =========================================================================
  async getDashboardSummary() {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/dashboard/summary/`)
    return { data: res.data }
  },

  async getAuditLogs() {
    const cid = getCompanyId()
    const res = await api.get(`${hrmsBase(cid)}/audit-logs/`)
    return { data: unpackList(res) }
  },
}
