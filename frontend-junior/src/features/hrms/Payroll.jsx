import {
  useEffect,
  useMemo,
  useState,
} from 'react'

import { useSelector } from 'react-redux'

import useAuth
  from '../../hooks/useAuth'

import usePageAccess
  from '../../hooks/usePageAccess'

import Alert
  from '../../components/Alert'

import Button
  from '../../components/Button'

import PageHeader
  from '../../components/PageHeader'

import Input
  from '../../components/Input'

import {
  getErrorMessage,
} from '../../utils/errors'

import { selectActiveCompanyId } from '../../utils/companySelectors'

import {
  recordAudit,
} from '../../utils/audit'

import {
  formatINR,
  numberToWordsINR,
  formatDateIN,
  maskBankAcc,
} from '../../utils/formatters'

import Modal
  from '../inventory/components/Modal'

import {
  hrService,
} from './hrService'

import {
  allowedCompanyIds,
} from './permissions'

import {
  currentMonth,
  downloadCsv,
  formatDate,
  formatMoney,
  monthDates,
  monthRange,
  round2,
  todayStr,
} from './hrUtils'

import '../companies/Companies.css'
import './Hrms.css'
import './Payroll.css'
import MySalary from './MySalary'


const EMPTY_FORM = {
  user: '',
  effective_from: '',
  basic: '',
  allowances: '',
  incentives: '',
  bonus: '',
  other: '',
  deductions: '',
  note: '',
}


const COMPANY_DISPLAY_NAMES = {
  1: 'CMHP',
  2: 'CMHP Pharma',
  3: 'Tej Biocare',
}


const num = (
  value
) =>
  Number(value) || 0


const grossOf = (
  salary
) =>
  num(salary.basic) +
  num(salary.allowances) +
  num(salary.incentives) +
  num(salary.bonus) +
  num(salary.other)


const netOf = (
  salary
) =>
  Math.max(
    round2(
      grossOf(salary) -
        num(
          salary.deductions
        )
    ),
    0
  )


function responseData(
  response
) {

  return (
    response?.data ??
    response ??
    []
  )
}


function weeklyOffTokens(
  shift
) {

  return String(
    shift?.weekly_off ||
      'Sunday'
  )
    .toLowerCase()
    .split(
      /[,/&]|\band\b/
    )
    .map(
      (token) =>
        token
          .trim()
          .slice(0, 3)
    )
    .filter(Boolean)
}


const WEEKDAY_TOKENS = [
  'sun',
  'mon',
  'tue',
  'wed',
  'thu',
  'fri',
  'sat',
]


function isWeeklyOff(
  dateStr,
  tokens
) {

  const day =
    new Date(
      `${dateStr}T00:00:00`
    ).getDay()

  return tokens.includes(
    WEEKDAY_TOKENS[day]
  )
}


function employeeMonthlySalary(
  employee
) {

  return num(
    employee?.monthly_salary ??
      employee?.salary ??
      employee?.monthlySalary ??
      employee?.salary_amount
  )
}


function companyDisplayName(
  companyId,
  companies = []
) {

  return (
    COMPANY_DISPLAY_NAMES[
      Number(companyId)
    ] ||
    companies.find(
      (company) =>
        Number(company.id) ===
        Number(companyId)
    )?.name ||
    `Company ${companyId || ''}`.trim()
  )
}


/*
 * Merge:
 *
 * 1. Real salary structures
 * 2. Employee monthly_salary
 *
 * This means:
 *
 * Add Employee
 *     ↓
 * monthly_salary
 *     ↓
 * Payroll automatically
 *
 */

function buildMergedStructures(
  structures,
  employees
) {
  const empById = new Map(
    (employees || []).map((e) => [Number(e.id), e])
  )

  return (structures || [])
    .filter((actual) => {
      const emp = empById.get(Number(actual.user))
      return !emp || emp.is_active !== false
    })
    .map((actual) => {
      const emp = empById.get(Number(actual.user))
      return {
        ...actual,
        virtual: false,
        employee_name:
          actual.employee_name ||
          emp?.display_name ||
          emp?.username ||
          `Employee #${actual.user}`,
      }
    })
}


/*
 * MONTHLY PAYROLL CALCULATION
 */

function buildPayrollRow({
  structure,
  employee,
  month,
  data,
  unmarkedPaid,
  adjustment,
  statutoryConfig,
}) {

  const {
    days,
  } =
    monthRange(
      month
    )

  const dates =
    monthDates(
      month
    )

  const today =
    todayStr()


  const records =
    new Map(
      data.attendance
        .filter(
          (record) =>
            Number(
              record.user
            ) ===
            Number(
              structure.user
            )
        )
        .map(
          (record) => [
            record.date,
            record,
          ]
        )
    )


  const holidayDates =
    new Set(
      data.holidays
        .filter(
          (holiday) =>
            !holiday.company ||
            Number(
              holiday.company
            ) ===
            Number(
              structure.company
            )
        )
        .map(
          (holiday) =>
            holiday.date
        )
    )


  const leaves =
    data.leaves.filter(
      (leave) =>
        Number(
          leave.user
        ) ===
          Number(
            structure.user
          ) &&
        leave.status ===
          'APPROVED'
    )


  const offTokens =
    weeklyOffTokens(
      employee?.shift
    )


  const leaveOn =
    (date) =>
      leaves.find(
        (leave) =>
          leave.from_date <=
            date &&
          leave.to_date >=
            date
      )


  const leavePaid =
    (request) => {

      if (!request) {
        return true
      }

      const type =
        data.leaveTypes.find(
          (leaveType) =>
            Number(
              leaveType.id
            ) ===
            Number(
              request.leave_type
            )
        )

      return type
        ? Boolean(
            type.paid
          )
        : true
    }


  const count = {

    worked: 0,

    halfDays: 0,

    paidLeave: 0,

    unpaidLeave: 0,

    offDays: 0,

    holidayDays: 0,

    absent: 0,

    unmarked: 0,

    upcoming: 0,

  }


  dates.forEach(
    (date) => {

      const record =
        records.get(
          date
        )


      if (record) {

        switch (
          record.status
        ) {

          case 'PRESENT':
          case 'LATE':
          case 'WFH':
          case 'EARLY_EXIT':

            count.worked += 1

            break


          case 'HALF_DAY':

            count.halfDays += 1

            break


          case 'LEAVE':

            if (
              leavePaid(
                leaveOn(
                  date
                )
              )
            ) {

              count.paidLeave += 1

            } else {

              count.unpaidLeave += 1

            }

            break


          case 'HOLIDAY':

            count.holidayDays += 1

            break


          case 'WEEKLY_OFF':

            count.offDays += 1

            break


          default:

            count.absent += 1

        }

        return

      }


      if (
        isWeeklyOff(
          date,
          offTokens
        )
      ) {

        count.offDays += 1

        return

      }


      if (
        holidayDates.has(
          date
        )
      ) {

        count.holidayDays += 1

        return

      }


      const leave =
        leaveOn(
          date
        )


      if (leave) {

        if (
          leavePaid(
            leave
          )
        ) {

          count.paidLeave += 1

        } else {

          count.unpaidLeave += 1

        }

        return

      }


      if (
        date > today
      ) {

        count.upcoming += 1

        return

      }


      count.unmarked += 1

    }
  )


  const payableDays =
    Math.min(
      days,
      count.worked +
        count.halfDays * 0.5 +
        count.paidLeave +
        count.offDays +
        count.holidayDays +
        count.upcoming +
        (
          unmarkedPaid
            ? count.unmarked
            : 0
        )
    )


  const fixedEarnings =
    num(
      structure.basic
    ) +
    num(
      structure.allowances
    ) +
    num(
      structure.other
    )


  const variableEarnings =
    num(
      structure.incentives
    ) +
    num(
      structure.bonus
    )


  const proratedFixed =
    round2(
      (
        fixedEarnings *
        payableDays
      ) / days
    )

  const proratedBasic =
    round2(
      (
        num(structure.basic) *
        payableDays
      ) / days
    )

  const earnings =
    round2(
      proratedFixed +
        variableEarnings
    )

  // Statutory deductions: PF, ESI, Professional Tax
  let pfDeduction = 0
  if (statutoryConfig?.pfEnabled) {
    const pfBasis = statutoryConfig.pfWageCap > 0
      ? Math.min(proratedBasic, statutoryConfig.pfWageCap)
      : proratedBasic
    pfDeduction = round2(pfBasis * ((statutoryConfig.pfEmployeeRate || 12) / 100))
  }

  let esiDeduction = 0
  if (statutoryConfig?.esiEnabled && earnings <= (statutoryConfig.esiGrossLimit || 21000)) {
    esiDeduction = round2(earnings * ((statutoryConfig.esiEmployeeRate || 0.75) / 100))
  }

  let ptDeduction = 0
  if (statutoryConfig?.ptEnabled && earnings > (statutoryConfig.ptSlabThreshold || 12000)) {
    ptDeduction = round2(statutoryConfig.ptAmount || 200)
  }

  const otherDeductions = num(structure.deductions)
  const deductions = round2(otherDeductions + pfDeduction + esiDeduction + ptDeduction)

  const net =
    Math.max(
      round2(
        earnings -
          deductions +
          adjustment
      ),
      0
    )


  return {

    user:
      structure.user,

    name:
      structure.employee_name,

    code:
      employee?.employee_id ||
      '',

    company:
      structure.company,

    days,

    ...count,

    payableDays,

    unpaidDays:
      round2(
        days -
          payableDays
      ),

    basic:
      num(
        structure.basic
      ),

    proratedBasic,

    allowances:
      num(
        structure.allowances
      ),

    other:
      num(
        structure.other
      ),

    incentives:
      num(
        structure.incentives
      ),

    bonus:
      num(
        structure.bonus
      ),

    earnings,

    pfDeduction,

    esiDeduction,

    ptDeduction,

    otherDeductions,

    deductions,

    adjustment,

    net,

    employee,

  }
}


/*
 * PAYMENT KEY
 */

function paymentKey(
  month,
  row
) {

  return (
    `${Number(
      row.company
    ) || 0}|${month}|${Number(
      row.user
    )}`
  )
}


/*
 * SALARY SLIP
 *
 * Company 1 -> CMHP
 * Company 2 -> Tej Biocare
 */

function downloadSalarySlip({
  row,
  month,
  companies,
  payment,
}) {
  const companyName = companyDisplayName(row.company, companies)
  const paidDate = payment?.paidAt ? formatDateIN(payment.paidAt) : '—'
  const netInWords = numberToWordsINR(row.net)

  const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Salary Slip - ${row.name} - ${month}</title>
<style>
  @page {
    size: A4 portrait;
    margin: 15mm;
  }
  * { box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    background: #f1f5f9;
    margin: 0;
    padding: 24px;
    color: #1e293b;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .slip-container {
    max-width: 820px;
    margin: 0 auto;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
    padding: 32px;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.08);
  }
  .no-print {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    margin-bottom: 20px;
  }
  .btn-print {
    background: #0284c7;
    color: #fff;
    border: none;
    padding: 9px 18px;
    font-weight: 600;
    font-size: 14px;
    border-radius: 6px;
    cursor: pointer;
  }
  .btn-print:hover { background: #0369a1; }
  .header {
    border-bottom: 2px solid #0284c7;
    padding-bottom: 16px;
    margin-bottom: 20px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }
  .company-title {
    font-size: 24px;
    font-weight: 700;
    color: #0f172a;
    margin: 0 0 4px 0;
  }
  .company-sub {
    font-size: 13px;
    color: #64748b;
    margin: 0;
  }
  .slip-badge {
    text-align: right;
  }
  .badge-tag {
    display: inline-block;
    background: #e0f2fe;
    color: #0369a1;
    font-size: 12px;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 20px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 4px;
  }
  .month-text {
    font-size: 13px;
    font-weight: 600;
    color: #334155;
  }
  .grid-info {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 14px;
    margin-bottom: 20px;
    font-size: 12px;
  }
  .info-item label {
    display: block;
    color: #64748b;
    font-size: 11px;
    text-transform: uppercase;
    margin-bottom: 2px;
  }
  .info-item span {
    font-weight: 600;
    color: #0f172a;
  }
  .att-summary {
    display: flex;
    justify-content: space-between;
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-radius: 8px;
    padding: 10px 16px;
    margin-bottom: 20px;
    font-size: 12px;
  }
  .att-item {
    text-align: center;
  }
  .att-item div:first-child {
    font-size: 11px;
    color: #166534;
  }
  .att-item div:last-child {
    font-size: 14px;
    font-weight: 700;
    color: #14532d;
  }
  .tables-wrap {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-bottom: 20px;
  }
  table.comp-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
  }
  table.comp-table th {
    background: #f1f5f9;
    color: #334155;
    padding: 8px 10px;
    text-align: left;
    border-bottom: 2px solid #cbd5e1;
    font-weight: 700;
  }
  table.comp-table th:last-child {
    text-align: right;
  }
  table.comp-table td {
    padding: 7px 10px;
    border-bottom: 1px solid #f1f5f9;
  }
  table.comp-table td:last-child {
    text-align: right;
    font-weight: 600;
  }
  .total-row td {
    border-top: 1px solid #cbd5e1;
    border-bottom: none;
    font-weight: 700 !important;
    background: #f8fafc;
    padding-top: 9px;
    padding-bottom: 9px;
  }
  .net-box {
    background: #0f172a;
    color: #ffffff;
    border-radius: 8px;
    padding: 16px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
  }
  .net-label {
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: #94a3b8;
  }
  .net-words {
    font-size: 12px;
    color: #cbd5e1;
    margin-top: 4px;
    font-style: italic;
  }
  .net-amount {
    font-size: 24px;
    font-weight: 700;
    color: #38bdf8;
  }
  .sign-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 40px;
    margin-top: 36px;
    padding-top: 20px;
  }
  .sign-line {
    border-top: 1px dashed #94a3b8;
    text-align: center;
    padding-top: 6px;
    font-size: 12px;
    color: #64748b;
    font-weight: 600;
  }
  .footer-note {
    margin-top: 24px;
    text-align: center;
    font-size: 11px;
    color: #94a3b8;
    border-top: 1px solid #e2e8f0;
    padding-top: 12px;
  }
  @media print {
    body {
      background: #fff;
      padding: 0;
    }
    .slip-container {
      border: none;
      box-shadow: none;
      padding: 0;
      max-width: 100%;
    }
    .no-print {
      display: none !important;
    }
  }
</style>
</head>
<body>
  <div class="slip-container">
    <div class="no-print">
      <button class="btn-print" onclick="window.print()">🖨️ Print Payslip</button>
    </div>

    <div class="header">
      <div>
        <h1 class="company-title">${companyName}</h1>
        <p class="company-sub">Pharmaceutical Formulation & Healthcare ERP • Registered Office</p>
      </div>
      <div class="slip-badge">
        <span class="badge-tag">PAYSLIP</span>
        <div class="month-text">Month: ${month}</div>
      </div>
    </div>

    <div class="grid-info">
      <div class="info-item">
        <label>Employee Name</label>
        <span>${row.name}</span>
      </div>
      <div class="info-item">
        <label>Employee ID</label>
        <span>${row.code || '—'}</span>
      </div>
      <div class="info-item">
        <label>Company</label>
        <span>${companyName}</span>
      </div>
      <div class="info-item">
        <label>Payment Status</label>
        <span style="color:${payment?.status === 'PAID' ? '#16a34a' : '#d97706'};">${payment?.status === 'PAID' ? `PAID (${paidDate})` : (payment?.status || 'UNPAID')}</span>
      </div>
      <div class="info-item">
        <label>Bank Name</label>
        <span>${row.employee?.bank_name || row.bankName || 'Bank Transfer'}</span>
      </div>
      <div class="info-item">
        <label>Bank Account</label>
        <span>${(row.employee?.bank_account_number || row.employee?.bank_account_no || row.bankAccountNumber) ? maskBankAcc(row.employee?.bank_account_number || row.employee?.bank_account_no || row.bankAccountNumber) : '—'}</span>
      </div>
      <div class="info-item">
        <label>IFSC Code</label>
        <span>${row.employee?.bank_ifsc || row.bankIfsc || '—'}</span>
      </div>
      <div class="info-item">
        <label>PAN Number</label>
        <span>${row.employee?.pan || row.employee?.pan_number || row.pan || '—'}</span>
      </div>
    </div>

    <div class="att-summary">
      <div class="att-item">
        <div>Calendar Days</div>
        <div>${row.days}</div>
      </div>
      <div class="att-item">
        <div>Days Worked</div>
        <div>${row.worked}</div>
      </div>
      <div class="att-item">
        <div>Paid Leaves</div>
        <div>${row.paidLeave}</div>
      </div>
      <div class="att-item">
        <div>Holidays / Offs</div>
        <div>${row.holidayDays + row.offDays}</div>
      </div>
      <div class="att-item">
        <div>Loss of Pay (LOP)</div>
        <div style="color:#dc2626;">${row.unpaidDays}</div>
      </div>
      <div class="att-item">
        <div>Payable Days</div>
        <div style="color:#0284c7;">${row.payableDays}</div>
      </div>
    </div>

    <div class="tables-wrap">
      <div>
        <table class="comp-table">
          <thead>
            <tr>
              <th>Earnings</th>
              <th>Amount</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Basic Salary (Prorated)</td>
              <td>${formatINR(row.proratedBasic || row.basic)}</td>
            </tr>
            <tr>
              <td>Special Allowances / HRA</td>
              <td>${formatINR(row.allowances)}</td>
            </tr>
            ${row.incentives > 0 ? `<tr><td>Incentives</td><td>${formatINR(row.incentives)}</td></tr>` : ''}
            ${row.bonus > 0 ? `<tr><td>Bonus</td><td>${formatINR(row.bonus)}</td></tr>` : ''}
            ${row.other > 0 ? `<tr><td>Other Allowances</td><td>${formatINR(row.other)}</td></tr>` : ''}
            ${row.overtimePay > 0 ? `<tr><td>Overtime Pay (${row.overtimeHours || 0} hrs)</td><td>${formatINR(row.overtimePay)}</td></tr>` : ''}
            <tr class="total-row">
              <td>Gross Earnings</td>
              <td>${formatINR(row.earnings)}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div>
        <table class="comp-table">
          <thead>
            <tr>
              <th>Deductions</th>
              <th>Amount</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Provident Fund (EPF)</td>
              <td>${formatINR(row.pfDeduction || 0)}</td>
            </tr>
            <tr>
              <td>ESIC Contribution</td>
              <td>${formatINR(row.esiDeduction || 0)}</td>
            </tr>
            <tr>
              <td>Professional Tax (PT)</td>
              <td>${formatINR(row.ptDeduction || 0)}</td>
            </tr>
            ${row.tdsDeduction > 0 ? `<tr><td>TDS / Income Tax</td><td>${formatINR(row.tdsDeduction)}</td></tr>` : ''}
            ${row.otherDeductions > 0 ? `<tr><td>Other Deductions</td><td>${formatINR(row.otherDeductions)}</td></tr>` : ''}
            ${row.adjustment !== 0 ? `<tr><td>Adjustments (${row.adjustment > 0 ? '+' : '-'})</td><td>${formatINR(row.adjustment)}</td></tr>` : ''}
            <tr class="total-row">
              <td>Total Deductions</td>
              <td>${formatINR(row.deductions)}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="net-box">
      <div>
        <div class="net-label">Net Salary Payable</div>
        <div class="net-words">In Words: ${netInWords}</div>
      </div>
      <div class="net-amount">${formatINR(row.net)}</div>
    </div>

    <div class="sign-grid">
      <div class="sign-line">Employee Signature</div>
      <div class="sign-line">Authorized Signatory • For ${companyName}</div>
    </div>

    <div class="footer-note">
      This is a system generated document. No physical signature is required. Generated via CMHP ERP Payroll Management.
    </div>
  </div>
</body>
</html>`

  const blob = new Blob([html], { type: 'text/html;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `salary-slip-${row.code || row.user}-${month}.html`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}


function PayslipDrawer({ row, month, companies, onClose, onDownload, onMarkPaid }) {
  if (!row) return null

  const isPaid = row.payment?.status === 'PAID'
  const companyName = companyDisplayName(row.company, companies)
  const employee = row.employee || {}

  return (
    <div className="hr-drawer-backdrop" onClick={onClose}>
      <div className="hr-drawer" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 680 }}>
        <div className="hr-drawer-header">
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
              <span className="dash-pill" style={{ margin: 0, padding: '3px 8px', fontSize: 11 }}>
                {companyName}
              </span>
              <span className={`status-badge ${isPaid ? 'status-approved' : 'status-pending'}`}>
                {isPaid ? '● PAID' : '● PENDING'}
              </span>
            </div>
            <h3 style={{ margin: 0, fontSize: 18, color: '#0f172a' }}>
              Salary Slip • {month}
            </h3>
          </div>
          <button
            type="button"
            className="company-link"
            style={{ fontSize: 20, cursor: 'pointer', padding: '4px 10px', color: '#64748b' }}
            onClick={onClose}
            aria-label="Close"
          >
            ✕
          </button>
        </div>

        <div className="hr-drawer-body">
          {/* Employee Header Card */}
          <div style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '14px 18px', background: '#f8fafc', borderRadius: 12, border: '1px solid #e2e8f0', marginBottom: 16 }}>
            <div style={{ width: 46, height: 46, borderRadius: '50%', background: '#0284c7', color: '#ffffff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: 16 }}>
              {row.name ? row.name.split(' ').map((n) => n[0]).slice(0, 2).join('').toUpperCase() : 'EMP'}
            </div>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: '#0f172a' }}>{row.name}</div>
              <div style={{ fontSize: 12, color: '#64748b' }}>
                ID: <strong>{row.code || '—'}</strong> • {employee.designation || 'Staff'} • {employee.department?.name || employee.department || 'General'}
              </div>
            </div>
          </div>

          {/* Statutory & Banking Particulars */}
          <div style={{ background: '#ffffff', border: '1px solid #e2e8f0', borderRadius: 12, padding: 14, marginBottom: 16 }}>
            <div style={{ fontSize: 11, fontWeight: 700, textTransform: 'uppercase', letterSpacing: 0.5, color: '#64748b', marginBottom: 10 }}>
              Statutory & Bank Particulars
            </div>
            <div className="hr-detail-grid">
              <div className="hr-detail-field">
                <span className="hr-detail-label">Date of Joining</span>
                <span className="hr-detail-val">{employee.joining_date ? formatDateIN(employee.joining_date) : '—'}</span>
              </div>
              <div className="hr-detail-field">
                <span className="hr-detail-label">PAN Number</span>
                <span className="hr-detail-val">{employee.pan || employee.pan_number || row.pan || '—'}</span>
              </div>
              <div className="hr-detail-field">
                <span className="hr-detail-label">Bank Name</span>
                <span className="hr-detail-val">{employee.bank_name || row.bankName || 'Bank Transfer'}</span>
              </div>
              <div className="hr-detail-field">
                <span className="hr-detail-label">Bank Account</span>
                <span className="hr-detail-val">{maskBankAcc(employee.bank_account_number || employee.bank_account_no || row.bankAccountNumber) || '—'}</span>
              </div>
              <div className="hr-detail-field">
                <span className="hr-detail-label">IFSC Code</span>
                <span className="hr-detail-val">{employee.bank_ifsc || row.bankIfsc || '—'}</span>
              </div>
              <div className="hr-detail-field">
                <span className="hr-detail-label">Payment Mode</span>
                <span className="hr-detail-val">{row.payment?.method || 'NEFT / RTGS'}</span>
              </div>
            </div>
          </div>

          {/* Attendance Breakdown */}
          <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 12, padding: 12, marginBottom: 16, display: 'flex', justifyContent: 'space-around', textAlign: 'center' }}>
            <div>
              <div style={{ fontSize: 11, color: '#64748b', fontWeight: 600 }}>Total Month Days</div>
              <div style={{ fontSize: 16, fontWeight: 700, color: '#0f172a' }}>{row.days}</div>
            </div>
            <div style={{ borderLeft: '1px solid #cbd5e1' }} />
            <div>
              <div style={{ fontSize: 11, color: '#16a34a', fontWeight: 600 }}>Payable Days</div>
              <div style={{ fontSize: 16, fontWeight: 700, color: '#16a34a' }}>{row.payableDays}</div>
            </div>
            <div style={{ borderLeft: '1px solid #cbd5e1' }} />
            <div>
              <div style={{ fontSize: 11, color: '#dc2626', fontWeight: 600 }}>Unpaid / LOP Days</div>
              <div style={{ fontSize: 16, fontWeight: 700, color: '#dc2626' }}>{row.unpaidDays}</div>
            </div>
          </div>

          {/* Earnings & Deductions Breakdown (Grouped side by side) */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: 14, marginBottom: 16 }}>
            {/* Earnings Card */}
            <div style={{ border: '1px solid #bbf7d0', background: '#f0fdf4', borderRadius: 12, padding: 14 }}>
              <div style={{ fontSize: 13, fontWeight: 700, color: '#166534', borderBottom: '1px solid #bbf7d0', paddingBottom: 8, marginBottom: 10, display: 'flex', justifyContent: 'space-between' }}>
                <span>💰 Earnings</span>
                <span>Amount (₹)</span>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8, fontSize: 13 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#334155' }}>Basic Salary</span>
                  <span style={{ fontWeight: 600 }}>{formatINR(row.proratedBasic || row.basic)}</span>
                </div>
                {row.allowances > 0 && (
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#334155' }}>Allowances & HRA</span>
                    <span style={{ fontWeight: 600 }}>{formatINR(row.allowances)}</span>
                  </div>
                )}
                {row.incentives > 0 && (
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#334155' }}>Incentives</span>
                    <span style={{ fontWeight: 600 }}>{formatINR(row.incentives)}</span>
                  </div>
                )}
                {row.bonus > 0 && (
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#334155' }}>Bonus</span>
                    <span style={{ fontWeight: 600 }}>{formatINR(row.bonus)}</span>
                  </div>
                )}
                {row.other > 0 && (
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#334155' }}>Other Earnings</span>
                    <span style={{ fontWeight: 600 }}>{formatINR(row.other)}</span>
                  </div>
                )}
                {row.overtimePay > 0 && (
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#334155' }}>Overtime Pay ({row.overtimeHours || 0}h)</span>
                    <span style={{ fontWeight: 600 }}>{formatINR(row.overtimePay)}</span>
                  </div>
                )}
                <div style={{ borderTop: '1px dashed #86efac', paddingTop: 8, marginTop: 4, display: 'flex', justifyContent: 'space-between', fontWeight: 700, color: '#15803d' }}>
                  <span>Total Gross</span>
                  <span>{formatINR(row.earnings)}</span>
                </div>
              </div>
            </div>

            {/* Deductions Card */}
            <div style={{ border: '1px solid #fecaca', background: '#fef2f2', borderRadius: 12, padding: 14 }}>
              <div style={{ fontSize: 13, fontWeight: 700, color: '#991b1b', borderBottom: '1px solid #fecaca', paddingBottom: 8, marginBottom: 10, display: 'flex', justifyContent: 'space-between' }}>
                <span>🛡️ Deductions</span>
                <span>Amount (₹)</span>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8, fontSize: 13 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#334155' }}>EPF (Employee)</span>
                  <span style={{ fontWeight: 600 }}>{formatINR(row.pfDeduction || 0)}</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#334155' }}>ESIC (Employee)</span>
                  <span style={{ fontWeight: 600 }}>{formatINR(row.esiDeduction || 0)}</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#334155' }}>Professional Tax (PT)</span>
                  <span style={{ fontWeight: 600 }}>{formatINR(row.ptDeduction || 0)}</span>
                </div>
                {row.tdsDeduction > 0 && (
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#334155' }}>TDS</span>
                    <span style={{ fontWeight: 600 }}>{formatINR(row.tdsDeduction)}</span>
                  </div>
                )}
                {row.otherDeductions > 0 && (
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#334155' }}>Other Deductions</span>
                    <span style={{ fontWeight: 600 }}>{formatINR(row.otherDeductions)}</span>
                  </div>
                )}
                <div style={{ borderTop: '1px dashed #fca5a5', paddingTop: 8, marginTop: 4, display: 'flex', justifyContent: 'space-between', fontWeight: 700, color: '#b91c1c' }}>
                  <span>Total Deductions</span>
                  <span>{formatINR(row.deductions)}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Net Pay Callout */}
          <div style={{ background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)', color: '#ffffff', borderRadius: 12, padding: '16px 20px', marginBottom: 16 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 4 }}>
              <span style={{ fontSize: 13, textTransform: 'uppercase', letterSpacing: 0.5, opacity: 0.9 }}>Net Payable Salary</span>
              <span style={{ fontSize: 24, fontWeight: 800 }}>{formatINR(row.net)}</span>
            </div>
            <div style={{ fontSize: 12, opacity: 0.85 }}>
              In Words: <em>{numberToWordsINR(row.net)}</em>
            </div>
            {row.adjustment !== 0 && (
              <div style={{ fontSize: 11, opacity: 0.75, marginTop: 4 }}>
                Includes adjustment: {formatINR(row.adjustment)}
              </div>
            )}
          </div>

          {isPaid && row.payment?.paidAt && (
            <div style={{ fontSize: 12, color: '#16a34a', background: '#f0fdf4', padding: '10px 14px', borderRadius: 8, border: '1px solid #bbf7d0' }}>
              ✓ Disbursed on {formatDateIN(row.payment.paidAt)} via {row.payment.method || 'Bank Transfer'}
            </div>
          )}
        </div>

        <div className="hr-drawer-footer">
          <Button variant="secondary" onClick={onDownload}>
            🖨️ Download / Print Slip
          </Button>
          {!isPaid && onMarkPaid && (
            <Button onClick={onMarkPaid}>
              💰 Mark Paid
            </Button>
          )}
          <Button variant="secondary" onClick={onClose}>
            Close
          </Button>
        </div>
      </div>
    </div>
  )
}


export default function Payroll({ initialTab = 'structures' }) {
  const { user } = useAuth()
  const { canView, canEdit } = usePageAccess()
  const activeCompanyId = useSelector(selectActiveCompanyId)

  const scopedCompanies = allowedCompanyIds(user)
  const canViewPayroll = canView('payroll')
  const canManage = canEdit('payroll')

  const [tab, setTab] = useState(initialTab || 'structures')
  useEffect(() => {
    if (initialTab) setTab(initialTab)
  }, [initialTab])

  const [structures, setStructures] = useState([])
  const [employees, setEmployees] = useState([])
  const [companies, setCompanies] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [successMsg, setSuccessMsg] = useState('')
  const [companyFilter, setCompanyFilter] = useState('ALL')

  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(EMPTY_FORM)
  const [saving, setSaving] = useState(false)

  const [month, setMonth] = useState(currentMonth())
  const [searchQuery, setSearchQuery] = useState('')
  const [departmentFilter, setDepartmentFilter] = useState('ALL')
  const [selectedSlipRow, setSelectedSlipRow] = useState(null)
  const [unmarkedPaid, setUnmarkedPaid] = useState(false)

  // Live backend adjustments draft buffer + preview + runs + statutory settings
  const [adjustments, setAdjustments] = useState({})
  const [previewState, setPreviewState] = useState({
    run: null,
    records: [],
    settings: null,
  })
  const [payrollRuns, setPayrollRuns] = useState([])
  const [settingsForm, setSettingsForm] = useState(null)
  const [savingSettings, setSavingSettings] = useState(false)

  const [payrollLoading, setPayrollLoading] = useState(false)
  const [payrollError, setPayrollError] = useState('')

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const [structuresResponse, employeesResponse, companiesResponse, runsResponse, settingsResponse] =
        await Promise.all([
          hrService.getSalaryStructures(scopedCompanies),
          hrService.getEmployees(scopedCompanies),
          hrService.getCompanies(),
          hrService.getPayrollRuns().catch(() => ({ data: [] })),
          hrService.getSettings().catch(() => ({ data: null })),
        ])

      setStructures(responseData(structuresResponse))
      setEmployees(responseData(employeesResponse))
      setCompanies(
        responseData(companiesResponse).filter((company) => company?.is_active !== false)
      )
      setPayrollRuns(responseData(runsResponse))
      if (settingsResponse?.data) {
        setSettingsForm(settingsResponse.data)
      }
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  const loadPreview = async (targetMonth = month, treatUnmarkedPaid = unmarkedPaid) => {
    if (!/^\d{4}-\d{2}$/.test(String(targetMonth || ''))) return
    setPayrollLoading(true)
    setPayrollError('')
    try {
      const res = await hrService.getPayrollPreview(targetMonth, treatUnmarkedPaid)
      const data = res?.data || {}
      const rawRecs = data.records ?? data.rows
      const recs = Array.isArray(rawRecs) ? rawRecs : []
      setPreviewState({
        run: data.run || null,
        records: recs,
        settings: data.settings || null,
      })
      if (data.settings && !settingsForm) {
        setSettingsForm(data.settings)
      }
      // Sync draft adjustments state with server values for this month
      setAdjustments((prev) => {
        const next = { ...prev }
        recs.forEach((rec) => {
          next[`${targetMonth}|${rec.user}`] = String(rec.adjustment ?? 0)
        })
        return next
      })
    } catch (err) {
      setPayrollError(getErrorMessage(err))
    } finally {
      setPayrollLoading(false)
    }
  }

  useEffect(() => {
    load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeCompanyId])

  useEffect(() => {
    if (tab === 'payroll' && month) {
      loadPreview(month, unmarkedPaid)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tab, month, unmarkedPaid, activeCompanyId])


  const mergedStructures =
    useMemo(
      () =>
        buildMergedStructures(
          structures,
          employees
        ),
      [
        structures,
        employees,
      ]
    )


  const employeeById =
    useMemo(
      () =>
        new Map(
          employees.map(
            (employee) => [
              Number(
                employee.id
              ),
              employee,
            ]
          )
        ),
      [employees]
    )


  const visibleStructures =
    useMemo(
      () => {

        if (
          companyFilter ===
          'ALL'
        ) {
          return mergedStructures
        }

        return mergedStructures.filter(
          (structure) =>
            Number(
              structure.company
            ) ===
            Number(
              companyFilter
            )
        )

      },
      [
        mergedStructures,
        companyFilter,
      ]
    )


  const availableEmployees =
    useMemo(
      () =>
        employees.filter(
          (employee) =>
            !structures.some(
              (structure) =>
                Number(
                  structure.user
                ) ===
                Number(
                  employee.id
                )
            )
        ),
      [
        employees,
        structures,
      ]
    )


  const payrollRows = useMemo(() => {
    return (previewState.records || [])
      .filter((rec) => {
        if (companyFilter === 'ALL') return true
        return Number(rec.company) === Number(companyFilter)
      })
      .map((rec) => {
        const employee = employeeById.get(Number(rec.user)) || {
          id: rec.user,
          display_name: rec.employee_name,
          employee_id: rec.employee_code,
          department: rec.department_name,
          designation: rec.designation_name,
          joining_date: rec.joining_date,
          pan: rec.pan,
          bank_name: rec.bank_name,
          bank_account_number: rec.bank_account_number,
          bank_ifsc: rec.bank_ifsc,
        }
        const paidDays = Number(rec.payable_days || 0)
        const totalDays = Number(rec.total_working_days ?? rec.days_in_month ?? monthRange(month).days ?? 0)
        const unpaidDays = round2(
          rec.unpaid_days ??
            (Number(rec.unpaid_leave_days || 0) + Number(rec.absent_days || 0))
        )
        const basic = round2(rec.basic || 0)
        const allowances = round2(rec.allowances || 0)
        const incentives = round2(rec.incentives || 0)
        const bonus = round2(rec.bonus || 0)
        const other = round2(rec.other_earnings || 0)
        const overtimePay = round2(rec.overtime_pay || 0)
        const overtimeHours = round2(rec.overtime_hours || 0)
        const pfDeduction = round2(rec.pf_deduction || 0)
        const esiDeduction = round2(rec.esi_deduction || 0)
        const ptDeduction = round2(rec.pt_deduction || 0)
        const tdsDeduction = round2(rec.tds_deduction || 0)
        const otherDeductions = round2(rec.other_deductions || 0)
        const deductions = round2(rec.deductions || 0)
        const earnings = round2(rec.gross_salary || 0)
        const adjustment = round2(rec.adjustment || 0)
        const net = round2(rec.net_salary || 0)

        return {
          id: rec.id,
          user: rec.user,
          company: rec.company || activeCompanyId,
          code: rec.employee_code || employee?.employee_id || '—',
          name: rec.employee_name || employee?.display_name || `User #${rec.user}`,
          employee,
          pan: rec.pan || employee?.pan || '',
          bankName: rec.bank_name || employee?.bank_name || '',
          bankAccountNumber: rec.bank_account_number || employee?.bank_account_number || '',
          bankIfsc: rec.bank_ifsc || employee?.bank_ifsc || '',
          days: totalDays,
          worked: round2(Number(rec.present_days || 0) + Number(rec.half_days || 0) * 0.5),
          paidLeave: Number(rec.paid_leave_days || 0),
          holidayDays: Number(rec.holiday_days || 0),
          offDays: Number(rec.weekly_off_days || 0),
          payableDays: paidDays,
          unpaidDays,
          basic,
          proratedBasic: basic,
          allowances,
          incentives,
          bonus,
          other,
          overtimeHours,
          overtimePay,
          earnings,
          pfDeduction,
          esiDeduction,
          ptDeduction,
          tdsDeduction,
          otherDeductions,
          deductions,
          adjustment,
          net,
          payment:
            rec.status === 'PAID'
              ? {
                  status: 'PAID',
                  paidAt: rec.payment_date || rec.updated_at,
                  method: rec.payment_mode || 'Bank Transfer',
                }
              : { status: rec.status || 'UNPAID' },
        }
      })
      .sort((a, b) => String(a.name || '').localeCompare(String(b.name || '')))
  }, [previewState.records, employeeById, companyFilter, activeCompanyId])


  const departments = useMemo(() => {
    const set = new Set()
    employees.forEach((emp) => {
      const d = emp.department?.name || emp.department || emp.department_name
      if (d) set.add(d)
    })
    return Array.from(set).sort()
  }, [employees])

  const totals =
    useMemo(
      () => {
        let paidCount = 0
        let paidNet = 0
        const acc = payrollRows.reduce(
          (
            sum,
            row
          ) => {
            const isPaid = row.payment?.status === 'PAID'
            if (isPaid) {
              paidCount++
              paidNet += row.net
            }
            return {
              earnings:
                round2(
                  sum.earnings +
                    row.earnings
                ),
              deductions:
                round2(
                  sum.deductions +
                    row.deductions
                ),
              adjustment:
                round2(
                  sum.adjustment +
                    row.adjustment
                ),
              net:
                round2(
                  sum.net +
                    row.net
                ),
            }
          },
          {
            earnings: 0,
            deductions: 0,
            adjustment: 0,
            net: 0,
          }
        )
        return {
          ...acc,
          paid: paidCount,
          paidNet: round2(paidNet),
          unpaidNet: round2(Math.max(acc.net - paidNet, 0)),
        }
      },
      [payrollRows]
    )

  const filteredPayrollRows = useMemo(() => {
    return payrollRows.filter((row) => {
      const q = searchQuery.trim().toLowerCase()
      const matchesSearch =
        !q ||
        (row.name && row.name.toLowerCase().includes(q)) ||
        (row.code && row.code.toLowerCase().includes(q))
      const emp = row.employee || employeeById.get(Number(row.user))
      const empDept = emp?.department?.name || emp?.department || emp?.department_name || ''
      const matchesDept = departmentFilter === 'ALL' || empDept === departmentFilter
      return matchesSearch && matchesDept
    })
  }, [payrollRows, searchQuery, departmentFilter, employeeById])

  const filteredStructures = useMemo(() => {
    return visibleStructures.filter((structure) => {
      const q = searchQuery.trim().toLowerCase()
      const emp = employeeById.get(Number(structure.user))
      const matchesSearch =
        !q ||
        (structure.employee_name && structure.employee_name.toLowerCase().includes(q)) ||
        (emp?.employee_id && emp.employee_id.toLowerCase().includes(q))
      const empDept = emp?.department?.name || emp?.department || emp?.department_name || ''
      const matchesDept = departmentFilter === 'ALL' || empDept === departmentFilter
      return matchesSearch && matchesDept
    })
  }, [visibleStructures, searchQuery, departmentFilter, employeeById])


  const formGross =
    grossOf(
      form
    )


  const formNet =
    Math.max(
      round2(
        formGross -
          num(
            form.deductions
          )
      ),
      0
    )


  const openCreate =
    () => {

      setEditing(
        null
      )

      setForm(
        EMPTY_FORM
      )

      setError(
        ''
      )

      setModalOpen(
        true
      )

    }


  const openEdit =
    (structure) => {

      setEditing(
        structure
      )

      setForm({

        user:
          String(
            structure.user
          ),

        effective_from:
          structure.effective_from ||
          '',

        basic:
          String(
            structure.basic ??
              ''
          ),

        allowances:
          String(
            structure.allowances ??
              ''
          ),

        incentives:
          String(
            structure.incentives ??
              ''
          ),

        bonus:
          String(
            structure.bonus ??
              ''
          ),

        other:
          String(
            structure.other ??
              ''
          ),

        deductions:
          String(
            structure.deductions ??
              ''
          ),

        note:
          structure.note ||
          '',

      })


      setError(
        ''
      )

      setModalOpen(
        true
      )

    }


  const closeModal =
    () => {

      if (
        saving
      ) {
        return
      }

      setModalOpen(
        false
      )

      setEditing(
        null
      )

      setError(
        ''
      )

    }


  const handleChange =
    (event) => {

      const {
        name,
        value,
      } =
        event.target

      setForm(
        (current) => ({
          ...current,
          [name]:
            value,
        })
      )

    }


  const save =
    async (event) => {

      event.preventDefault()


      if (
        !form.user
      ) {

        setError(
          'Please select an employee.'
        )

        return

      }


      if (
        !(num(
          form.basic
        ) > 0)
      ) {

        setError(
          'Basic salary must be greater than zero.'
        )

        return

      }


      if (
        num(
          form.deductions
        ) >
        formGross
      ) {

        setError(
          'Deductions cannot be more than gross salary.'
        )

        return

      }


      const employee =
        employeeById.get(
          Number(
            form.user
          )
        )


      if (!employee) {

        setError(
          'Employee record was not found.'
        )

        return

      }


      setSaving(
        true
      )

      setError(
        ''
      )


      try {

        const payload = {

          user:
            Number(
              form.user
            ),

          company:
            Number(
              employee.primary_company
            ),

          effective_from:
            form.effective_from ||
            null,

          basic:
            num(
              form.basic
            ),

          allowances:
            num(
              form.allowances
            ),

          incentives:
            num(
              form.incentives
            ),

          bonus:
            num(
              form.bonus
            ),

          other:
            num(
              form.other
            ),

          deductions:
            num(
              form.deductions
            ),

          note:
            form.note.trim(),

        }


        if (
          editing?.virtual
        ) {

          await hrService.createSalaryStructure(
            payload
          )

          await hrService.updateEmployee(
            employee.id,
            {
              monthly_salary:
                num(
                  form.basic
                ),
            }
          )

        } else if (
          editing
        ) {

          await hrService.updateSalaryStructure(
            editing.id,
            payload
          )

          await hrService.updateEmployee(
            employee.id,
            {
              monthly_salary:
                num(
                  form.basic
                ),
            }
          )

        } else {

          await hrService.createSalaryStructure(
            payload
          )

          await hrService.updateEmployee(
            employee.id,
            {
              monthly_salary:
                num(
                  form.basic
                ),
            }
          )

        }


        closeModal()

        await load()

      } catch (err) {

        setError(
          getErrorMessage(
            err
          )
        )

      } finally {

        setSaving(
          false
        )

      }

    }


  const remove =
    async (
      structure
    ) => {

      if (
        structure.virtual
      ) {

        setError(
          'This salary comes from the employee profile. Edit it instead of removing it.'
        )

        return

      }


      if (
        !window.confirm(
          `Remove the salary structure of ${structure.employee_name}?`
        )
      ) {
        return
      }


      setError(
        ''
      )


      try {

        await hrService.removeSalaryStructure(
          structure.id
        )

        await load()

      } catch (err) {

        setError(
          getErrorMessage(
            err
          )
        )

      }

    }


  const setAdjustment = (userId, value) => {
    setAdjustments((current) => ({
      ...current,
      [`${month}|${userId}`]: value,
    }))
  }

  const commitAdjustment = async (userId) => {
    if (runStatus !== 'DRAFT') return
    const val = Number(adjustments[`${month}|${userId}`] || 0)
    try {
      await hrService.savePayrollAdjustment({
        user: Number(userId),
        month,
        amount: val,
      })
      await loadPreview(month, unmarkedPaid)
    } catch (err) {
      setPayrollError(getErrorMessage(err))
    }
  }

  const markPaid = async (row) => {
    if (row.payment?.status === 'PAID') return
    if (runStatus === 'DRAFT') {
      setPayrollError('Please process and approve the payroll run before marking individual salaries as paid.')
      return
    }

    const confirmed = window.confirm(
      `Mark ${row.name}'s ${month} salary of ${formatMoney(row.net)} as PAID?`
    )
    if (!confirmed) return

    setPayrollError('')
    try {
      await hrService.markPayrollPaid({
        user_id: row.user,
        month,
        payment_mode: 'Bank Transfer',
      })
      recordAudit({
        action: 'erp/payrollPayment',
        payload: { user: row.user, company: row.company, month, amount: row.net, status: 'PAID' },
      })
      setSuccessMsg(`Marked ${row.name}'s salary as PAID.`)
      await Promise.all([loadPreview(month, unmarkedPaid), load()])
    } catch (err) {
      setPayrollError(getErrorMessage(err))
    }
  }

  const downloadSlip = (row) => {
    if (!row) return
    downloadSalarySlip({
      row,
      month,
      companies,
      payment: row.payment,
    })
  }

  const currentRun = useMemo(() => {
    if (previewState.run && previewState.run.month === month) {
      return previewState.run
    }
    return payrollRuns.find((r) => r.month === month) || null
  }, [previewState.run, payrollRuns, month])

  const runStatus = currentRun?.status || 'DRAFT'

  const processPayroll = async () => {
    setPayrollError('')
    setPayrollLoading(true)
    try {
      await hrService.processPayroll(month, unmarkedPaid)
      recordAudit({
        action: 'hr/payrollProcessed',
        entityType: 'PayrollRun',
        entityId: `${month}`,
        payload: { month, totalGross: totals.earnings, totalNet: totals.net, count: payrollRows.length },
      })
      setSuccessMsg(`Payroll processed and attendance locked for ${month}.`)
      await Promise.all([loadPreview(month, unmarkedPaid), load()])
    } catch (err) {
      setPayrollError(getErrorMessage(err))
    } finally {
      setPayrollLoading(false)
    }
  }

  const approvePayroll = async () => {
    setPayrollError('')
    try {
      await hrService.approvePayroll(month)
      recordAudit({
        action: 'hr/payrollApproved',
        entityType: 'PayrollRun',
        entityId: `${month}`,
        payload: { month, approvedBy: user?.username },
      })
      setSuccessMsg(`Payroll approved for ${month}.`)
      await Promise.all([loadPreview(month, unmarkedPaid), load()])
    } catch (err) {
      setPayrollError(getErrorMessage(err))
    }
  }

  const markAllPaid = async () => {
    if (payrollRows.length === 0) return
    const confirmed = window.confirm(
      `Mark all ${payrollRows.length} salaries for ${month} (${formatINR(totals.net)}) as PAID?`
    )
    if (!confirmed) return

    setPayrollError('')
    try {
      await hrService.markAllPayrollPaid(month)
      recordAudit({
        action: 'hr/payrollFinalized',
        entityType: 'PayrollRun',
        entityId: `${month}`,
        payload: { month, totalNet: totals.net, count: payrollRows.length },
      })
      setSuccessMsg(`All salaries for ${month} marked as PAID.`)
      await Promise.all([loadPreview(month, unmarkedPaid), load()])
    } catch (err) {
      setPayrollError(getErrorMessage(err))
    }
  }

  const revertPayroll = async (targetStatus = 'DRAFT') => {
    if (!currentRun) return
    const confirmed = window.confirm(
      `Revert payroll run for ${month} back to ${targetStatus}?`
    )
    if (!confirmed) return

    setPayrollError('')
    try {
      await hrService.revertPayroll(month, targetStatus)
      recordAudit({
        action: 'hr/payrollReverted',
        entityType: 'PayrollRun',
        entityId: String(currentRun.id),
        payload: { month, revertedTo: targetStatus },
      })
      setSuccessMsg(`Payroll run reverted to ${targetStatus}.`)
      await Promise.all([loadPreview(month, unmarkedPaid), load()])
    } catch (err) {
      setPayrollError(getErrorMessage(err))
    }
  }

  const saveCompanySettings = async (e) => {
    e.preventDefault()
    if (!settingsForm) return
    setSavingSettings(true)
    setError('')
    try {
      const res = await hrService.updateSettings(settingsForm)
      setSettingsForm(res?.data || settingsForm)
      setSuccessMsg('Company HRMS policy & statutory settings saved.')
      if (month) await loadPreview(month, unmarkedPaid)
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setSavingSettings(false)
    }
  }

  const exportBankTransfer = () => {
    downloadCsv(
      `bank-transfer-${month}.csv`,
      [
        { key: 'sr', label: 'Sr No', csv: (_, index) => index + 1 },
        { key: 'code', label: 'Employee ID' },
        { key: 'name', label: 'Beneficiary Name' },
        { key: 'bank_name', label: 'Bank Name', csv: (row) => row.employee?.bank_name || row.bankName || 'Bank Transfer' },
        { key: 'account', label: 'Account Number', csv: (row) => row.employee?.bank_account_number || row.employee?.bank_account_no || row.bankAccountNumber || '—' },
        { key: 'ifsc', label: 'IFSC Code', csv: (row) => row.employee?.bank_ifsc || row.bankIfsc || '—' },
        { key: 'net', label: 'Amount (INR)', csv: (row) => row.net.toFixed(2) },
        { key: 'remarks', label: 'Remarks', csv: () => `Salary for ${month}` },
      ],
      payrollRows
    )
  }

  const exportPayroll = () => {
    downloadCsv(
      `payroll-register-${month}.csv`,
      [
        { key: 'code', label: 'Employee ID' },
        { key: 'name', label: 'Employee' },
        {
          key: 'company',
          label: 'Company',
          csv: (row) => companyDisplayName(row.company, companies),
        },
        { key: 'days', label: 'Days in month' },
        { key: 'payableDays', label: 'Payable days' },
        { key: 'unpaidDays', label: 'Unpaid days' },
        { key: 'basic', label: 'Basic' },
        { key: 'allowances', label: 'Allowances' },
        { key: 'earnings', label: 'Gross Earnings' },
        { key: 'pfDeduction', label: 'EPF Deduction' },
        { key: 'esiDeduction', label: 'ESIC Deduction' },
        { key: 'ptDeduction', label: 'PT Deduction' },
        { key: 'otherDeductions', label: 'Other Deductions' },
        { key: 'deductions', label: 'Total Deductions' },
        { key: 'adjustment', label: 'Adjustment' },
        { key: 'net', label: 'Net Payable' },
        {
          key: 'payment_status',
          label: 'Payment Status',
          csv: (row) => row.payment?.status || 'UNPAID',
        },
        {
          key: 'paid_at',
          label: 'Paid At',
          csv: (row) => row.payment?.paidAt || '',
        },
      ],
      payrollRows
    )
  }


  if (!canViewPayroll) {
    return <MySalary />
  }


  return (
    <div className="hr-page">
      <PageHeader
        breadcrumbs={['HRMS', 'Payroll']}
        title="Payroll Management"
        subtitle="Manage salary structures, process monthly salaries, configure statutory compliance, and generate payslips."
      >
        {canManage && tab === 'structures' ? (
          <Button onClick={openCreate}>+ Add Salary Structure</Button>
        ) : tab === 'payroll' ? (
          <>
            <Button variant="secondary" onClick={exportPayroll} disabled={payrollRows.length === 0}>
              📥 Register CSV
            </Button>
            <Button variant="secondary" onClick={exportBankTransfer} disabled={payrollRows.length === 0}>
              🏦 Bank Transfer CSV
            </Button>
            {canManage && runStatus === 'DRAFT' && (
              <Button onClick={processPayroll} disabled={payrollRows.length === 0 || payrollLoading}>
                ⚡ Process Payroll
              </Button>
            )}
            {canManage && runStatus === 'PROCESSED' && (
              <Button onClick={approvePayroll} disabled={payrollRows.length === 0}>
                ✓ Approve Payroll
              </Button>
            )}
            {canManage && runStatus === 'APPROVED' && (
              <Button onClick={markAllPaid} disabled={payrollRows.length === 0}>
                💰 Disburse & Mark Paid
              </Button>
            )}
          </>
        ) : null}
      </PageHeader>

      {/* 5 KPI SUMMARY CARDS */}
      <div className="hr-kpis-grid" style={{ marginBottom: 20 }}>
        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">Total Payroll</span>
            <span style={{ fontSize: 18 }}>💳</span>
          </div>
          <div className="hr-kpi-val" style={{ color: '#0284c7' }}>{formatINR(totals.net)}</div>
          <div className="hr-kpi-sub">Month: {month} • Net total</div>
        </div>

        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">Gross Earnings</span>
            <span style={{ fontSize: 18 }}>📈</span>
          </div>
          <div className="hr-kpi-val" style={{ color: '#16a34a' }}>{formatINR(totals.earnings)}</div>
          <div className="hr-kpi-sub">Basic + allowances + bonus</div>
        </div>

        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">Total Deductions</span>
            <span style={{ fontSize: 18 }}>📉</span>
          </div>
          <div className="hr-kpi-val" style={{ color: '#dc2626' }}>{formatINR(totals.deductions)}</div>
          <div className="hr-kpi-sub">PF, ESI, PT & other statutory</div>
        </div>

        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">Net Payable Balance</span>
            <span style={{ fontSize: 18 }}>💰</span>
          </div>
          <div className="hr-kpi-val" style={{ color: '#059669' }}>{formatINR(totals.unpaidNet)}</div>
          <div className="hr-kpi-sub">
            {totals.paid} paid • {payrollRows.length - totals.paid} pending
          </div>
        </div>

        <div className="hr-kpi-link">
          <div className="hr-kpi-head">
            <span className="hr-kpi-title">Employees Processed</span>
            <span style={{ fontSize: 18 }}>👥</span>
          </div>
          <div className="hr-kpi-val">{payrollRows.length}</div>
          <div className="hr-kpi-sub">
            Stage: <span style={{ fontWeight: 700, color: runStatus === 'PAID' ? '#16a34a' : runStatus === 'APPROVED' ? '#0284c7' : '#d97706' }}>{runStatus}</span>
          </div>
        </div>
      </div>

      {error && !modalOpen && (
        <Alert type="error" style={{ marginBottom: 16 }}>
          {error}
        </Alert>
      )}

      {successMsg && (
        <div style={{ marginBottom: 16 }}>
          <Alert type="success" message={successMsg} onDismiss={() => setSuccessMsg('')} />
        </div>
      )}

      <section className="company-panel">
        <div className="hr-tabs" style={{ marginBottom: 16 }}>
          <button
            type="button"
            className={tab === 'structures' ? 'hr-tab active' : 'hr-tab'}
            onClick={() => setTab('structures')}
          >
            📋 Salary Structures Master ({visibleStructures.length})
          </button>

          <button
            type="button"
            className={tab === 'payroll' ? 'hr-tab active' : 'hr-tab'}
            onClick={() => setTab('payroll')}
          >
            💼 Monthly Payroll Run ({payrollRows.length})
          </button>

          <button
            type="button"
            className={tab === 'history' ? 'hr-tab active' : 'hr-tab'}
            onClick={() => setTab('history')}
          >
            📚 Payroll Run History ({payrollRuns.length})
          </button>

          <button
            type="button"
            className={tab === 'settings' ? 'hr-tab active' : 'hr-tab'}
            onClick={() => setTab('settings')}
          >
            ⚙️ Statutory &amp; Policy Settings
          </button>
        </div>

        {tab === 'structures' && (
          <>
            {/* SALARY STRUCTURE ARCHITECTURE OVERVIEW */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: 16, marginBottom: 18 }}>
              <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 12, padding: 16 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                  <span style={{ fontSize: 18 }}>💰</span>
                  <strong style={{ color: '#0f172a', fontSize: 14 }}>Earnings Components</strong>
                </div>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 12, color: '#475569', lineHeight: 1.6 }}>
                  <li><strong>Basic Wage:</strong> Core fixed salary component (statutory base for PF)</li>
                  <li><strong>House Rent & Allowances:</strong> Fixed tax-optimized allowances</li>
                  <li><strong>Incentives & Commission:</strong> Monthly production and KPI-driven payouts</li>
                  <li><strong>Statutory Bonus & Ex-Gratia:</strong> Discretionary/annual allowances</li>
                </ul>
              </div>

              <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 12, padding: 16 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                  <span style={{ fontSize: 18 }}>🛡️</span>
                  <strong style={{ color: '#0f172a', fontSize: 14 }}>Deductions & Compliance</strong>
                </div>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 12, color: '#475569', lineHeight: 1.6 }}>
                  <li><strong>EPF (Employee PF):</strong> 12% of basic wages up to ₹15,000 wage ceiling</li>
                  <li><strong>ESIC (Health Insurance):</strong> 0.75% of gross wages for gross ≤ ₹21,000/mo</li>
                  <li><strong>Professional Tax (PT):</strong> State slab (₹200/mo above ₹12,000 threshold)</li>
                  <li><strong>Voluntary Deductions:</strong> Loan recovery, salary advances and TDS</li>
                </ul>
              </div>
            </div>

            {/* STRUCTURES TOOLBAR */}
            <div className="hr-toolbar" style={{ marginBottom: 16, flexWrap: 'wrap', gap: 12 }}>
              <div className="hr-filters" style={{ flex: 1, minWidth: 280, display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center' }}>
                <input
                  className="company-search"
                  placeholder="Search by employee name or ID..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  style={{ minWidth: 220, flex: 1 }}
                />

                <select
                  className="field-input"
                  value={companyFilter}
                  onChange={(e) => setCompanyFilter(e.target.value)}
                  style={{ minWidth: 150 }}
                >
                  <option value="ALL">All companies</option>
                  {companies.map((company) => (
                    <option key={company.id} value={company.id}>
                      {companyDisplayName(company.id, companies)}
                    </option>
                  ))}
                </select>

                <select
                  className="field-input"
                  value={departmentFilter}
                  onChange={(e) => setDepartmentFilter(e.target.value)}
                  style={{ minWidth: 150 }}
                >
                  <option value="ALL">All departments</option>
                  {departments.map((dept) => (
                    <option key={dept} value={dept}>
                      {dept}
                    </option>
                  ))}
                </select>

                {(searchQuery || companyFilter !== 'ALL' || departmentFilter !== 'ALL') && (
                  <Button
                    variant="secondary"
                    onClick={() => {
                      setSearchQuery('')
                      setCompanyFilter('ALL')
                      setDepartmentFilter('ALL')
                    }}
                    style={{ fontSize: 12 }}
                  >
                    Clear filters
                  </Button>
                )}
              </div>

              {canManage && (
                <div style={{ display: 'flex', gap: 10 }}>
                  <Button onClick={openCreate}>+ Add salary structure</Button>
                </div>
              )}
            </div>

            <div className="company-table-wrap">
              <table className="company-table">
                <thead>
                  <tr>
                    <th>Employee</th>
                    <th>Department</th>
                    <th>Company</th>
                    <th className="hr-num">Basic</th>
                    <th className="hr-num">Allowances</th>
                    <th className="hr-num">Other</th>
                    <th className="hr-num">Deductions</th>
                    <th className="hr-num">Net / Mo</th>
                    <th>Effective</th>
                    <th>Source</th>
                    <th className="company-actions">Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {loading && (
                    <tr>
                      <td colSpan="11" className="company-empty">
                        Loading salary structures...
                      </td>
                    </tr>
                  )}

                  {!loading &&
                    filteredStructures.map((structure) => {
                      const emp = employeeById.get(Number(structure.user))
                      return (
                        <tr key={structure.id}>
                          <td>
                            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                              <div style={{ width: 32, height: 32, borderRadius: '50%', background: '#e0f2fe', color: '#0284c7', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 12 }}>
                                {structure.employee_name ? structure.employee_name.split(' ').map((n) => n[0]).slice(0, 2).join('').toUpperCase() : 'E'}
                              </div>
                              <div>
                                <strong>{structure.employee_name}</strong>
                                <span className="company-address">{emp?.employee_id || '—'}</span>
                              </div>
                            </div>
                          </td>

                          <td>{emp?.department?.name || emp?.department || emp?.department_name || '—'}</td>

                          <td>{companyDisplayName(structure.company, companies)}</td>

                          <td className="hr-num">{formatMoney(structure.basic)}</td>

                          <td className="hr-num">{formatMoney(structure.allowances)}</td>

                          <td className="hr-num">
                            {formatMoney(
                              num(structure.incentives) + num(structure.bonus) + num(structure.other)
                            )}
                          </td>

                          <td className="hr-num">{formatMoney(structure.deductions)}</td>

                          <td className="hr-num">
                            <strong>{formatMoney(netOf(structure))}</strong>
                          </td>

                          <td>{formatDate(structure.effective_from)}</td>

                          <td>
                            <span className="company-status active">
                              {structure.virtual ? 'Employee profile' : 'Salary structure'}
                            </span>
                          </td>

                          <td className="company-actions">
                            {canManage ? (
                              <>
                                <button
                                  type="button"
                                  className="table-edit"
                                  onClick={() => openEdit(structure)}
                                >
                                  Edit salary
                                </button>

                                {!structure.virtual && (
                                  <button
                                    type="button"
                                    className="table-delete"
                                    onClick={() => remove(structure)}
                                  >
                                    Delete
                                  </button>
                                )}
                              </>
                            ) : (
                              <span style={{ fontSize: 11.5, color: '#94a3b8' }}>View only</span>
                            )}
                          </td>
                        </tr>
                      )
                    })}

                  {!loading && filteredStructures.length === 0 && (
                    <tr>
                      <td colSpan="11" className="company-empty">
                        {visibleStructures.length === 0
                          ? 'No salary structures configured for the selected company.'
                          : 'No employees match the current filters.'}
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </>
        )}

        {tab === 'payroll' && (
          <>
            {/* PAYROLL STAGE ALERT BANNER */}
            <div style={{ marginBottom: 16 }}>
              {runStatus === 'DRAFT' && (
                <div className="hr-note" style={{ background: '#f0f9ff', borderLeft: '4px solid #0284c7', margin: 0, padding: '12px 16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
                    <div>
                      📋 <strong>Draft Stage:</strong> Attendance is open for regularization and adjustments can be edited. Click <strong>Process Payroll</strong> to lock attendance and calculate final figures.
                    </div>
                    {canManage && (
                      <Button onClick={processPayroll} disabled={payrollRows.length === 0 || payrollLoading}>
                        ⚡ Process Payroll
                      </Button>
                    )}
                  </div>
                </div>
              )}

              {runStatus === 'PROCESSED' && (
                <div className="hr-note" style={{ background: '#fefce8', borderLeft: '4px solid #eab308', margin: 0, padding: '12px 16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
                    <div>
                      🔒 <strong>Processed Stage:</strong> Attendance records for {month} are frozen against edits. Verify figures and click <strong>Approve Payroll</strong>.
                    </div>
                    {canManage && (
                      <div style={{ display: 'flex', gap: 8 }}>
                        <Button variant="secondary" onClick={() => revertPayroll('DRAFT')}>
                          ↺ Revert to Draft
                        </Button>
                        <Button onClick={approvePayroll} disabled={payrollRows.length === 0}>
                          ✓ Approve Payroll
                        </Button>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {runStatus === 'APPROVED' && (
                <div className="hr-note" style={{ background: '#f0fdf4', borderLeft: '4px solid #22c55e', margin: 0, padding: '12px 16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
                    <div>
                      ✅ <strong>Approved Stage:</strong> Approved by management. Upload bank transfer file to bank portal and click <strong>Disburse & Mark Paid</strong>.
                    </div>
                    {canManage && (
                      <div style={{ display: 'flex', gap: 8 }}>
                        <Button variant="secondary" onClick={() => revertPayroll('PROCESSED')}>
                          ↺ Revert
                        </Button>
                        <Button onClick={markAllPaid} disabled={payrollRows.length === 0}>
                          💰 Disburse & Mark Paid
                        </Button>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {runStatus === 'PAID' && (
                <div className="hr-note" style={{ background: '#f0fdf4', borderLeft: '4px solid #16a34a', margin: 0, padding: '12px 16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
                    <div>
                      🎉 <strong>Finalized & Paid:</strong> All salaries for {month} have been disbursed and permanently archived. Download individual payslips or registers below.
                    </div>
                    <span className="status-badge status-approved" style={{ fontSize: 13, padding: '6px 14px' }}>
                      ✓ All {payrollRows.length} Salaries Disbursed
                    </span>
                  </div>
                </div>
              )}
            </div>

            {/* MONTHLY PAYROLL TOOLBAR */}
            <div className="hr-toolbar" style={{ marginBottom: 16, flexWrap: 'wrap', gap: 12 }}>
              <div className="hr-filters" style={{ flex: 1, minWidth: 280, display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center' }}>
                <input
                  className="company-search"
                  placeholder="Search employee name or ID..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  style={{ minWidth: 200, flex: 1 }}
                />

                <input
                  className="field-input"
                  type="month"
                  value={month}
                  onChange={(e) => setMonth(e.target.value)}
                  style={{ minWidth: 140 }}
                  aria-label="Payroll Month"
                />

                <select
                  className="field-input"
                  value={companyFilter}
                  onChange={(e) => setCompanyFilter(e.target.value)}
                  style={{ minWidth: 140 }}
                >
                  <option value="ALL">All companies</option>
                  {companies.map((company) => (
                    <option key={company.id} value={company.id}>
                      {companyDisplayName(company.id, companies)}
                    </option>
                  ))}
                </select>

                <select
                  className="field-input"
                  value={departmentFilter}
                  onChange={(e) => setDepartmentFilter(e.target.value)}
                  style={{ minWidth: 140 }}
                >
                  <option value="ALL">All departments</option>
                  {departments.map((dept) => (
                    <option key={dept} value={dept}>
                      {dept}
                    </option>
                  ))}
                </select>

                <select
                  className="field-input"
                  value={unmarkedPaid ? 'PAID' : 'UNPAID'}
                  onChange={(e) => setUnmarkedPaid(e.target.value === 'PAID')}
                  disabled={runStatus !== 'DRAFT'}
                  style={{ minWidth: 160 }}
                >
                  <option value="UNPAID">Unmarked: Unpaid (LOP)</option>
                  <option value="PAID">Unmarked: Paid days</option>
                </select>

                {(searchQuery || companyFilter !== 'ALL' || departmentFilter !== 'ALL') && (
                  <Button
                    variant="secondary"
                    onClick={() => {
                      setSearchQuery('')
                      setCompanyFilter('ALL')
                      setDepartmentFilter('ALL')
                    }}
                    style={{ fontSize: 12 }}
                  >
                    Clear filters
                  </Button>
                )}
              </div>

              <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                <Button variant="secondary" onClick={exportPayroll} disabled={payrollRows.length === 0}>
                  Register CSV
                </Button>
                <Button variant="secondary" onClick={exportBankTransfer} disabled={payrollRows.length === 0}>
                  Bank File CSV
                </Button>
              </div>
            </div>

            {payrollError && (
              <Alert type="error" style={{ marginBottom: 16 }}>
                {payrollError}
              </Alert>
            )}

            <div className="company-table-wrap">
              <table className="company-table">
                <thead>
                  <tr>
                    <th>Employee</th>
                    <th>Department</th>
                    <th>Company</th>
                    <th className="hr-num">Payable Days</th>
                    <th className="hr-num">Unpaid (LOP)</th>
                    <th className="hr-num">Gross</th>
                    <th className="hr-num">Statutory (PF/ESI/PT)</th>
                    <th className="hr-num">Other Ded.</th>
                    <th className="hr-num">Adjustment</th>
                    <th className="hr-num">Net Payable</th>
                    <th>Status</th>
                    <th className="company-actions">Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {payrollLoading && (
                    <tr>
                      <td colSpan="12" className="company-empty">
                        Calculating payroll...
                      </td>
                    </tr>
                  )}

                  {!payrollLoading &&
                    filteredPayrollRows.map((row) => {
                      const paid = row.payment?.status === 'PAID'
                      const emp = row.employee || employeeById.get(Number(row.user))

                      return (
                        <tr key={row.user}>
                          <td>
                            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                              <div style={{ width: 32, height: 32, borderRadius: '50%', background: '#e0f2fe', color: '#0284c7', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 12 }}>
                                {row.name ? row.name.split(' ').map((n) => n[0]).slice(0, 2).join('').toUpperCase() : 'E'}
                              </div>
                              <div>
                                <strong>{row.name}</strong>
                                <span className="company-address">{row.code || '—'}</span>
                              </div>
                            </div>
                          </td>

                          <td>{emp?.department?.name || emp?.department || emp?.department_name || '—'}</td>

                          <td>{companyDisplayName(row.company, companies)}</td>

                          <td className="hr-num">
                            <strong>{row.payableDays}</strong> / {row.days}
                          </td>

                          <td className="hr-num" style={{ color: row.unpaidDays > 0 ? '#dc2626' : undefined }}>
                            {row.unpaidDays}
                          </td>

                          <td className="hr-num">{formatMoney(row.earnings)}</td>

                          <td className="hr-num" title={`PF: ${formatMoney(row.pfDeduction || 0)} | ESI: ${formatMoney(row.esiDeduction || 0)} | PT: ${formatMoney(row.ptDeduction || 0)}`}>
                            {formatMoney((row.pfDeduction || 0) + (row.esiDeduction || 0) + (row.ptDeduction || 0))}
                          </td>

                          <td className="hr-num">{formatMoney(row.otherDeductions || 0)}</td>

                          <td className="hr-num">
                            <input
                              className="hr-adj-input"
                              type="number"
                              step="0.01"
                              value={adjustments[`${month}|${row.user}`] ?? ''}
                              onChange={(event) => setAdjustment(row.user, event.target.value)}
                              onBlur={() => commitAdjustment(row.user)}
                              onKeyDown={(e) => {
                                if (e.key === 'Enter') {
                                  e.target.blur()
                                }
                              }}
                              disabled={!canManage || paid || runStatus !== 'DRAFT'}
                              title={runStatus === 'DRAFT' ? 'Press Enter or blur to save adjustment' : 'Locked outside DRAFT stage'}
                            />
                          </td>

                          <td className="hr-num">
                            <strong style={{ color: '#0f172a', fontSize: 13 }}>{formatMoney(row.net)}</strong>
                          </td>

                          <td>
                            <span className={`status-badge ${paid ? 'status-approved' : 'status-pending'}`}>
                              {paid ? 'Paid' : (row.payment?.status || 'Unpaid')}
                            </span>
                          </td>

                          <td className="company-actions">
                            <button
                              type="button"
                              className="company-link"
                              onClick={() => setSelectedSlipRow(row)}
                              title="View complete payslip drawer"
                            >
                              📄 Payslip
                            </button>

                            {canManage && (
                              <button
                                type="button"
                                className="company-link"
                                onClick={() => markPaid(row)}
                                disabled={paid || runStatus === 'DRAFT' || runStatus === 'PAID'}
                              >
                                {paid ? 'Paid' : 'Pay'}
                              </button>
                            )}

                            <button
                              type="button"
                              className="company-link"
                              onClick={() => downloadSlip(row)}
                            >
                              Slip
                            </button>
                          </td>
                        </tr>
                      )
                    })}

                  {!payrollLoading && filteredPayrollRows.length === 0 && (
                    <tr>
                      <td colSpan="12" className="company-empty">
                        {payrollRows.length === 0
                          ? 'No salary configured for this company/month.'
                          : 'No employees match the current filters.'}
                      </td>
                    </tr>
                  )}

                  {!payrollLoading && filteredPayrollRows.length > 0 && (
                    <tr className="hr-total-row">
                      <td colSpan="5">
                        Total ({filteredPayrollRows.length} employee{filteredPayrollRows.length === 1 ? '' : 's'})
                      </td>
                      <td className="hr-num">
                        {formatMoney(filteredPayrollRows.reduce((sum, r) => sum + r.earnings, 0))}
                      </td>
                      <td className="hr-num">
                        {formatMoney(
                          filteredPayrollRows.reduce(
                            (sum, r) => sum + (r.pfDeduction || 0) + (r.esiDeduction || 0) + (r.ptDeduction || 0),
                            0
                          )
                        )}
                      </td>
                      <td className="hr-num">
                        {formatMoney(filteredPayrollRows.reduce((sum, r) => sum + (r.otherDeductions || 0), 0))}
                      </td>
                      <td className="hr-num">
                        {formatMoney(filteredPayrollRows.reduce((sum, r) => sum + r.adjustment, 0))}
                      </td>
                      <td className="hr-num">
                        <strong>
                          {formatMoney(filteredPayrollRows.reduce((sum, r) => sum + r.net, 0))}
                        </strong>
                      </td>
                      <td colSpan="2" />
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </>
        )}

        {tab === 'history' && (
          <div className="company-table-wrap">
            <table className="company-table">
              <thead>
                <tr>
                  <th>Month</th>
                  <th>Stage</th>
                  <th className="hr-num">Employees</th>
                  <th className="hr-num">Total Gross</th>
                  <th className="hr-num">Total Deductions</th>
                  <th className="hr-num">Total Net</th>
                  <th>Processed / Approved By</th>
                  <th className="company-actions">Open</th>
                </tr>
              </thead>
              <tbody>
                {payrollRuns.length === 0 ? (
                  <tr>
                    <td colSpan="8" className="company-empty">
                      No payroll runs finalized for this company yet.
                    </td>
                  </tr>
                ) : (
                  payrollRuns.map((run) => (
                    <tr key={run.id}>
                      <td><strong>{run.month}</strong></td>
                      <td>
                        <span className={`status-badge ${run.status === 'PAID' || run.status === 'APPROVED' ? 'status-approved' : 'status-pending'}`}>
                          {run.status}
                        </span>
                      </td>
                      <td className="hr-num">{run.employee_count ?? 0}</td>
                      <td className="hr-num">{formatMoney(run.total_gross || 0)}</td>
                      <td className="hr-num">{formatMoney(run.total_deductions || 0)}</td>
                      <td className="hr-num"><strong>{formatMoney(run.total_net || 0)}</strong></td>
                      <td style={{ fontSize: 12, color: '#64748b' }}>
                        {run.paid_by_name || run.approved_by_name || run.processed_by_name || 'System'}
                      </td>
                      <td className="company-actions">
                        <button
                          type="button"
                          className="company-link"
                          onClick={() => {
                            setMonth(run.month)
                            setTab('payroll')
                          }}
                        >
                          View Run
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        )}

        {tab === 'settings' && settingsForm && (
          <form onSubmit={saveCompanySettings} style={{ maxWidth: 820 }}>
            <h3 style={{ marginTop: 0, color: '#0f172a' }}>Company Payroll &amp; Statutory Settings</h3>
            <p style={{ fontSize: 13, color: '#64748b', marginBottom: 16 }}>
              Configure statutory rates (PF, ESIC, PT, TDS), overtime multiplier, late penalties, and working-days basis for this company.
            </p>
            <div className="company-form-grid">
              <div className="field">
                <label className="field-label">Payroll Working-Days Basis</label>
                <select
                  className="field-input"
                  value={settingsForm.payroll_basis || 'CALENDAR_DAYS'}
                  onChange={(e) => setSettingsForm({ ...settingsForm, payroll_basis: e.target.value })}
                >
                  <option value="CALENDAR_DAYS">Calendar Days in Month</option>
                  <option value="WORKING_DAYS_EXCL_OFF">Working Days (Excl. Weekly Offs)</option>
                  <option value="FIXED_30">Fixed 30 Days / Month</option>
                </select>
              </div>
              <Input
                label="Overtime Rate Multiplier"
                type="number"
                step="0.1"
                value={settingsForm.overtime_multiplier ?? 1.5}
                onChange={(e) => setSettingsForm({ ...settingsForm, overtime_multiplier: e.target.value })}
              />
              <Input
                label="PF Employee Rate (%)"
                type="number"
                step="0.01"
                value={settingsForm.pf_employee_rate ?? 12}
                onChange={(e) => setSettingsForm({ ...settingsForm, pf_employee_rate: e.target.value })}
              />
              <Input
                label="PF Wage Ceiling (₹)"
                type="number"
                step="1"
                value={settingsForm.pf_wage_cap ?? 15000}
                onChange={(e) => setSettingsForm({ ...settingsForm, pf_wage_cap: e.target.value })}
              />
              <Input
                label="ESI Employee Rate (%)"
                type="number"
                step="0.01"
                value={settingsForm.esi_employee_rate ?? 0.75}
                onChange={(e) => setSettingsForm({ ...settingsForm, esi_employee_rate: e.target.value })}
              />
              <Input
                label="ESI Gross Limit (₹)"
                type="number"
                step="1"
                value={settingsForm.esi_gross_limit ?? 21000}
                onChange={(e) => setSettingsForm({ ...settingsForm, esi_gross_limit: e.target.value })}
              />
              <Input
                label="PT Slab Threshold (₹)"
                type="number"
                step="1"
                value={settingsForm.pt_slab_threshold ?? 12000}
                onChange={(e) => setSettingsForm({ ...settingsForm, pt_slab_threshold: e.target.value })}
              />
              <Input
                label="PT Monthly Amount (₹)"
                type="number"
                step="1"
                value={settingsForm.pt_amount ?? 200}
                onChange={(e) => setSettingsForm({ ...settingsForm, pt_amount: e.target.value })}
              />
              <Input
                label="TDS Rate (%) (when enabled)"
                type="number"
                step="0.1"
                value={settingsForm.tds_rate ?? 0}
                onChange={(e) => setSettingsForm({ ...settingsForm, tds_rate: e.target.value })}
              />
              <div className="field" style={{ display: 'flex', flexDirection: 'column', gap: 8, justifyContent: 'center' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13 }}>
                  <input
                    type="checkbox"
                    checked={Boolean(settingsForm.pf_enabled)}
                    onChange={(e) => setSettingsForm({ ...settingsForm, pf_enabled: e.target.checked })}
                  />
                  Enable EPF Deduction
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13 }}>
                  <input
                    type="checkbox"
                    checked={Boolean(settingsForm.esi_enabled)}
                    onChange={(e) => setSettingsForm({ ...settingsForm, esi_enabled: e.target.checked })}
                  />
                  Enable ESIC Deduction
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13 }}>
                  <input
                    type="checkbox"
                    checked={Boolean(settingsForm.pt_enabled)}
                    onChange={(e) => setSettingsForm({ ...settingsForm, pt_enabled: e.target.checked })}
                  />
                  Enable Professional Tax (PT)
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13 }}>
                  <input
                    type="checkbox"
                    checked={Boolean(settingsForm.tds_enabled)}
                    onChange={(e) => setSettingsForm({ ...settingsForm, tds_enabled: e.target.checked })}
                  />
                  Enable TDS Deduction
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13 }}>
                  <input
                    type="checkbox"
                    checked={Boolean(settingsForm.sandwich_rule)}
                    onChange={(e) => setSettingsForm({ ...settingsForm, sandwich_rule: e.target.checked })}
                  />
                  Enable Leave Sandwich Rule
                </label>
              </div>
            </div>
            {canManage && (
              <div style={{ marginTop: 16 }}>
                <Button loading={savingSettings} type="submit">
                  Save Company Settings
                </Button>
              </div>
            )}
          </form>
        )}
      </section>

      {/* PAYSLIP DETAIL DRAWER */}
      {selectedSlipRow && (
        <PayslipDrawer
          row={selectedSlipRow}
          month={month}
          companies={companies}
          onClose={() => setSelectedSlipRow(null)}
          onDownload={() =>
            downloadSalarySlip({
              row: selectedSlipRow,
              month,
              companies,
              payment: selectedSlipRow.payment,
            })
          }
          onMarkPaid={canManage ? () => {
            markPaid(selectedSlipRow)
            setSelectedSlipRow((prev) => ({
              ...prev,
              payment: {
                status: 'PAID',
                paidAt: new Date().toISOString(),
                method: 'Bank Transfer',
              },
            }))
          } : undefined}
        />
      )}


      {modalOpen && (

        <Modal
          title={
            editing
              ? 'Edit salary structure'
              : 'Add salary structure'
          }
          onClose={
            closeModal
          }
          footer={(
            <>
              <Button
                variant="secondary"
                onClick={
                  closeModal
                }
              >
                Cancel
              </Button>

              <Button
                loading={
                  saving
                }
                onClick={
                  save
                }
              >
                {
                  editing
                    ? 'Save changes'
                    : 'Add structure'
                }
              </Button>
            </>
          )}
        >

          {error && (
            <Alert type="error">
              {error}
            </Alert>
          )}


          <form onSubmit={save}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
              {/* SECTION 1: EMPLOYEE & EFFECTIVE DATE */}
              <div style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 12, padding: 16 }}>
                <div style={{ fontSize: 13, fontWeight: 700, color: '#0f172a', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 6 }}>
                  <span>👤</span> Employee & Effective Date
                </div>
                <div className="company-form-grid">
                  <div className="field company-form-full">
                    <label className="field-label">Employee</label>
                    <select
                      className="field-input"
                      name="user"
                      value={form.user}
                      onChange={handleChange}
                      disabled={Boolean(editing)}
                      required
                    >
                      <option value="">Select employee</option>
                      {(editing ? employees : availableEmployees).map((employee) => (
                        <option key={employee.id} value={employee.id}>
                          {employee.display_name || employee.username}
                          {employee.employee_id ? ` (${employee.employee_id})` : ''}
                          {' - '}
                          {companyDisplayName(employee.primary_company, companies)}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="field">
                    <label className="field-label">Effective From</label>
                    <input
                      className="field-input"
                      type="date"
                      name="effective_from"
                      value={form.effective_from}
                      onChange={handleChange}
                    />
                  </div>

                  <div className="field">
                    <label className="field-label">Remarks / Note</label>
                    <input
                      className="field-input"
                      name="note"
                      value={form.note}
                      onChange={handleChange}
                      placeholder="Optional remarks"
                    />
                  </div>
                </div>
              </div>

              {/* SECTION 2: EARNINGS COMPONENTS */}
              <div style={{ background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: 12, padding: 16 }}>
                <div style={{ fontSize: 13, fontWeight: 700, color: '#166534', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 6 }}>
                  <span>💰</span> Earnings Components (₹ / Month)
                </div>
                <div className="company-form-grid">
                  <Input
                    label="Basic / Fixed Salary"
                    name="basic"
                    type="number"
                    min="0"
                    step="0.01"
                    value={form.basic}
                    onChange={handleChange}
                    required
                  />

                  <Input
                    label="House Rent & Allowances"
                    name="allowances"
                    type="number"
                    min="0"
                    step="0.01"
                    value={form.allowances}
                    onChange={handleChange}
                  />

                  <Input
                    label="Performance Incentives"
                    name="incentives"
                    type="number"
                    min="0"
                    step="0.01"
                    value={form.incentives}
                    onChange={handleChange}
                  />

                  <Input
                    label="Statutory Bonus"
                    name="bonus"
                    type="number"
                    min="0"
                    step="0.01"
                    value={form.bonus}
                    onChange={handleChange}
                  />

                  <div className="company-form-full">
                    <Input
                      label="Other Monthly Earnings"
                      name="other"
                      type="number"
                      min="0"
                      step="0.01"
                      value={form.other}
                      onChange={handleChange}
                    />
                  </div>
                </div>
              </div>

              {/* SECTION 3: DEDUCTIONS */}
              <div style={{ background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 12, padding: 16 }}>
                <div style={{ fontSize: 13, fontWeight: 700, color: '#991b1b', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 6 }}>
                  <span>🛡️</span> Other Deductions (₹ / Month)
                </div>
                <div className="company-form-grid">
                  <div className="company-form-full">
                    <Input
                      label="Fixed / Other Deductions (Loan, advance, etc.)"
                      name="deductions"
                      type="number"
                      min="0"
                      step="0.01"
                      value={form.deductions}
                      onChange={handleChange}
                    />
                    <div style={{ fontSize: 11, color: '#64748b', marginTop: 4 }}>
                      * Note: Statutory deductions (EPF 12%, ESIC 0.75%, PT ₹200) are automatically calculated during monthly payroll runs based on compliance guidelines.
                    </div>
                  </div>
                </div>
              </div>

              {/* LIVE SUMMARY BANNER */}
              <div style={{ background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)', color: '#ffffff', borderRadius: 12, padding: '14px 18px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
                <div>
                  <div style={{ fontSize: 12, opacity: 0.9 }}>Monthly Net Estimation</div>
                  <div style={{ fontSize: 20, fontWeight: 800 }}>{formatMoney(formNet)}</div>
                </div>
                <div style={{ fontSize: 13, opacity: 0.9 }}>
                  Gross: <strong>{formatMoney(formGross)}</strong> • Deductions: <strong>{formatMoney(num(form.deductions))}</strong>
                </div>
              </div>
            </div>
          </form>

        </Modal>

      )}

    </div>
  )
}