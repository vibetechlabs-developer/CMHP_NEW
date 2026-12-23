export const day = '2026-04-01'
export const paise = amount => Math.round(Number(amount) * 100)
const currency = n => (n / 100).toFixed(2)
const scaled = value => {
  if (!/^\d{1,10}(\.\d{1,4})?$/.test(String(value))) return null
  const [n, fraction = ''] = String(value).split('.')
  return BigInt(n + fraction.padEnd(4, '0'))
}
const rounded = n => (n + 500000n) / 1000000n
export const blankItem = () => ({ name: '', hsn: '', qty: '1', unit: 'NOS', rate: '', gst: '0' })
export const blank = kind => ({ kind, date: day, number: '', party: '', gstin: '', tax: 'Local',
  round_off: '0', total: '', items: [blankItem()] })

export function invoiceEntry(raw, mapping = {}) {
  const buy = raw.kind === 'Purchase'
  const party = raw.party.trim(), reference = raw.number.trim()
  let base = 0n, tax = 0n
  for (const item of raw.items) {
    const [qty, rate, gst] = ['qty', 'rate', 'gst'].map(k => scaled(item[k]))
    if (!qty || !rate || gst === null || gst > 1000000n)
      return { error: 'Enter positive quantities and rates. Check the GST percentage.' }
    if (raw.tax === 'None' && gst) return { error: 'Choose a GST split or enter zero GST.' }
    const gross = rounded(qty * rate)
    base += gross
    tax += rounded(gross * gst)
  }
  if (base <= 0n || base + tax >= 1000000000000n) return { error: 'Check the taxable amount.' }
  if (!/^-?\d+(\.\d{1,2})?$/.test(raw.round_off || '0') || Math.abs(Number(raw.round_off)) > 1)
    return { error: 'Round-off must be within ₹1, with at most two decimal places.' }
  const rounding = paise(raw.round_off || '0'), net = Number(base + tax) + rounding
  if (net <= 0) return { error: 'Net amount must be positive.' }
  const local = raw.tax === 'Local'
  const cgst = local ? Number((tax + 1n) / 2n) : 0
  const sgst = local ? Number(tax) - cgst : 0
  const igst = local ? 0 : Number(tax)
  const sign = buy ? -1 : 1
  const entries = [{ role: 'party', ledger: party || 'Select party', amount: currency(-sign * net) }]
  function line(role, fallback, amount) {
    if (amount) entries.push({ role, ledger: mapping[role] || fallback, amount: currency(sign * amount) })
  }
  line(raw.kind.toLowerCase(), 'QA ' + raw.kind, Number(base))
  line('rounding', 'QA Round Off', rounding)
  for (const [type, value] of Object.entries({ cgst, sgst, igst })) {
    line((buy ? 'input_' : '') + type, (buy ? 'QA Input ' : 'QA Output ') + type.toUpperCase(), value)
  }
  const total = currency(net)
  const error = !party || !reference || !raw.date ? 'Enter the party, reference and date.'
    : raw.items.some(x => !x.name.trim()) ? 'Enter a description for each line.'
    : raw.total && (!/^\d+(\.\d{1,2})?$/.test(raw.total) || paise(raw.total) !== net)
      ? 'The printed total differs from the calculated net. Check the original bill.' : ''
  return { error, kind: raw.kind, reference, date: raw.date, party, entries, total, taxable: currency(Number(base)),
    cgst: currency(cgst), sgst: currency(sgst), igst: currency(igst), rounding: currency(rounding),
    draft: { ...raw, number: reference, party, total, round_off: raw.round_off || '0' } }
}

export function bankEntry(row, bank) {
  const { kind, date, description } = row
  const party = row.party.trim(), reference = row.reference.trim()
  const signed = paise(row.amount)
  if (!bank.trim() || !party || party.toLowerCase() === bank.trim().toLowerCase() || !reference || !date ||
      !signed || !/^-?\d{1,10}(\.\d{1,2})?$/.test(row.amount)) return null
  if ((kind === 'Payment' && signed > 0) || (kind === 'Receipt' && signed < 0)) return null
  const total = currency(Math.abs(signed))
  return { kind, reference, party, date, total, entries: [
    { role: 'party', ledger: party, amount: currency(signed) },
    { role: 'bank', ledger: bank.trim(), amount: currency(-signed) }],
    bank: { kind, reference, party, bank: bank.trim(), date, narration: description,
      direction: signed > 0 ? 'in' : 'out', total } }
}

export function identity(row) {
  const fy = Number(row.date.slice(0, 4)) - Number(Number(row.date.slice(5, 7)) < 4)
  return JSON.stringify([fy, row.bank ? 'Bank' : row.kind, row.bank?.bank || (row.kind === 'Purchase' ? row.party : ''),
    row.reference].map(s => String(s).trim().toLowerCase()))
}

