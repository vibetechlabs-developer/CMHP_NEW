/*
 * HRMS SHARED HELPERS
 * -------------------------------------------------------------------------
 */

export function todayStr() {
  return new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' })
}

export function currentMonth() {
  return todayStr().slice(0, 7)
}

export const currentMonthStr = currentMonth

/* 'YYYY-MM' -> { from, to, days } */
export function monthRange(month) {
  const [year, mon] = month.split('-').map(Number)
  const days = new Date(year, mon, 0).getDate()

  return {
    from: `${month}-01`,
    to: `${month}-${String(days).padStart(2, '0')}`,
    days,
  }
}

/* 'YYYY-MM' -> ['YYYY-MM-01', 'YYYY-MM-02', ...] */
export function monthDates(month) {
  const { days } = monthRange(month)

  return Array.from(
    { length: days },
    (_, index) => `${month}-${String(index + 1).padStart(2, '0')}`
  )
}

export function round2(value) {
  return Math.round((Number(value) || 0) * 100) / 100
}

export function formatMoney(value) {
  const amount = Number(value) || 0

  return `\u20B9${amount.toLocaleString('en-IN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`
}

export function formatDate(value) {
  if (!value) {
    return '\u2014'
  }

  return new Date(`${value}T00:00:00`).toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

export function formatTime(iso) {
  if (!iso) {
    return '\u2014'
  }

  return new Date(iso).toLocaleTimeString('en-IN', {
    timeZone: 'Asia/Kolkata',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true,
  })
}

export function formatTime24(iso) {
  if (!iso) {
    return ''
  }

  const parts = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Asia/Kolkata',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }).formatToParts(new Date(iso))

  const hh = parts.find((p) => p.type === 'hour')?.value || '09'
  const mm = parts.find((p) => p.type === 'minute')?.value || '00'
  return `${hh}:${mm}`
}

export function companyDisplayName(companyId, companies = []) {
  if (!companyId) return 'Both Companies'
  const match = companies.find((c) => Number(c.id) === Number(companyId))
  if (match) {
    return match.display_name || match.name || match.legal_name || match.code
  }
  if (Number(companyId) === 3) return 'Tej Biocare'
  if (Number(companyId) === 2 || Number(companyId) === 1) return 'CMHP Pharma'
  return `Company #${companyId}`
}

function csvCell(value) {
  if (value === null || value === undefined) {
    return ''
  }

  const text = String(value)

  return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text
}

export function downloadCsv(filename, columns, rows) {
  const header = columns.map((column) => csvCell(column.label)).join(',')

  const lines = rows.map((row) =>
    columns
      .map((column) => csvCell(column.csv ? column.csv(row) : row[column.key]))
      .join(',')
  )

  const blob = new Blob(['\uFEFF' + [header, ...lines].join('\r\n')], {
    type: 'text/csv;charset=utf-8;',
  })

  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')

  link.href = url
  link.download = filename

  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

  URL.revokeObjectURL(url)
}
