import { useState } from 'react'
import Button from '../../components/Button'
import { formatINR } from '../../utils/formatters'
import { blank, blankItem, day, invoiceEntry, bankEntry, identity } from './educationBooks'

const cents = value => Math.round((Number(value) + Number.EPSILON) * 100) / 100

function inferSummaryGst(data, items) {
  const text = String(data.text || '')
  if (!items.length || items.some(item => Number(item.gst || 0) !== 0)) return null
  const rows = text.split(/\r?\n/).map(line => {
    const match = line.trim().match(/^(CGST|SGST|IGST|UTGST)(?![a-z])(.*)$/i)
    if (!match) return null
    const tail = match[2]
    const rateMatch = tail.match(/(?<![\d.])(\d+(?:\.\d{1,2})?)\s*%/)
    const rest = rateMatch ? tail.slice(0, rateMatch.index) + ' ' + tail.slice(rateMatch.index + rateMatch[0].length) : tail
    const amounts = [...rest.matchAll(/(?:₹\s*|Rs\.?\s*|INR\s*)?([\d][\d,]*(?:\.\d{1,2})?)/gi)]
    return { kind: match[1].toUpperCase(), rate: rateMatch ? Number(rateMatch[1]) : null,
      amount: amounts.length ? Number(amounts.at(-1)[1].replaceAll(',', '')) : null }
  }).filter(Boolean)
  const taxableMatch = text.match(/^\s*(?:taxable\s*(?:value|amount)?|sub\s*total)\s*[:-]?\s*(?:₹|Rs\.?|INR\s*)?\s*([\d,]+(?:\.\d{1,2})?)\s*$/im)
  if (!taxableMatch || !rows.length) return null

  const kinds = rows.map(row => row.kind)
  const kindSet = new Set(kinds)
  if (kindSet.size !== rows.length) return null
  const igst = kindSet.size === 1 && kindSet.has('IGST')
  const local = rows.length === 2 && (kindSet.has('CGST') && kindSet.has('SGST') || kindSet.has('CGST') && kindSet.has('UTGST'))
  if (!igst && !local) return null

  const bases = items.map(item => {
    const qty = Number(item.qty), rate = Number(item.rate)
    if (!(qty > 0) || !(rate > 0)) return null
    return cents(qty * rate)
  })
  if (bases.some(value => value === null)) return null
  const base = cents(bases.reduce((sum, value) => sum + value, 0))
  if (!(base > 0) || cents(Number(taxableMatch[1].replaceAll(',', ''))) !== base) return null

  const rates = []
  for (const row of rows) {
    const rate = row.rate ?? (row.amount !== null ? cents(row.amount * 100 / base) : null)
    if (!(rate > 0 && rate <= 100) || row.amount === null) return null
    const expected = cents(bases.reduce((sum, value) => sum + cents(value * rate / 100), 0))
    if (expected !== cents(row.amount)) return null
    rates.push(rate)
  }
  if (local && rates[0] !== rates[1]) return null
  const tax = cents(rows.reduce((sum, row) => sum + row.amount, 0))
  const printed = Number(data.total)
  if (!Number.isFinite(printed) || cents(base + tax + Number(data.round_off || 0)) !== cents(printed)) return null
  return rates.reduce((sum, rate) => sum + rate, 0)
}

function Field({ label, value, change, ...props }) {
  return <label>{label}<input value={value} onChange={e => change(e.target.value)} maxLength={120} {...props} /></label>
}

function Upload({ label, accept, read, camera = false, busy }) {
  return <label className="td-upload">{label}
    <input type="file" aria-label={label} accept={accept} capture={camera ? 'environment' : undefined}
      disabled={busy} onChange={e => {
        const file = e.target.files[0]
        e.target.value = ''
        if (file) read(file)
      }} />
  </label>
}

export function Entry({ kind, request, add, book, Ledgers, mapping, onKindDetected }) {
  const [raw, setRaw] = useState(() => blank(kind))
  const [source, setSource] = useState(null)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [verified, setVerified] = useState(false)
  const bill = invoiceEntry(raw, mapping)
  const duplicate = bill.entries && book.some(row => identity(row) === identity(bill))
  function edit(changes) {
    setRaw(prev => ({ ...prev, ...changes }))
    setVerified(false)
    setNotice('')
  }
  function chooseKind(nextKind) {
    const party = source
      ? ((nextKind === 'Purchase' ? source.supplier : source.customer) || raw.party)
      : raw.party
    setRaw(prev => ({ ...prev, kind: nextKind, party }))
    setVerified(false)
    setNotice('')
    onKindDetected?.(nextKind)
  }
  async function scan(file) {
    if (busy) return
    if (file.size > 12 * 1024 * 1024) return setNotice('Choose a bill up to 12 MB.')
    if ((raw.number || raw.party || raw.items[0].rate) && !window.confirm('Replace the current form with this scan?')) return
    setBusy(true)
    setNotice('Reading the bill…')
    try {
      const data = await request('scan', { file })
      const detectedKind = data.kind === 'Purchase' || data.kind === 'Sales' ? data.kind : kind
      const items = data.items?.length ? data.items.map(item => {
        const scannedItem = { ...item }
        delete scannedItem.disc
        return { ...blankItem(), ...scannedItem }
      }) : [blankItem()]
      const warnings = [...(data.warnings || [])]
      if (data.items?.some(item => Number(item.disc) > 0)) {
        warnings.push('A discount appears on this bill, but discount entry is not supported. The printed total may not match; verify the original invoice.')
      }
      const summaryRate = inferSummaryGst(data, items)
      if (summaryRate !== null) {
        items.forEach(item => { item.gst = String(summaryRate) })
        const keptWarnings = warnings.filter(w => !/GST appears in the invoice summary/i.test(w))
        warnings.splice(0, warnings.length, ...keptWarnings,
          `GST rate ${summaryRate}% was filled from the invoice summary. Verify every line.`)
      }
      edit({ ...blank(detectedKind), kind: detectedKind,
        party: (detectedKind === 'Purchase' ? data.supplier : data.customer) || data.party || '',
        number: data.number || '', date: data.date || '', total: data.total || '', gstin: data.gstin || '',
        tax: data.tax || (/\bIGST\b/i.test(data.text) ? 'IGST' : 'Local'), round_off: data.round_off || '0', items })
      setSource({ ...data, warnings })
      if (detectedKind !== kind) onKindDetected?.(detectedKind)
      setNotice(`${detectedKind !== kind ? `Detected a ${detectedKind.toLowerCase()} invoice and selected the matching ledger. ` : ''}Compare every field with the original. Correct any missing values.`)
    } catch (error) { setNotice(error.message) }
    finally { setBusy(false) }
  }
  function field(key, label, props) {
    return <Field label={label} value={raw[key]} change={v => edit({ [key]: v })} {...props} />
  }
  return <div>
    <div className="td-nav">
      <Upload label="Upload bill" accept=".png,.jpg,.jpeg,.pdf" read={scan} busy={busy} />
      <Upload label="Scan with camera" accept="image/*" read={scan} camera busy={busy} />
      <a href="/tally-education-sample.png" download>Sample bill</a>
      <small>JPG, PNG or PDF · One invoice per file</small>
    </div>
    {notice && <p role="status">{notice}</p>}
    {source?.warnings?.length > 0 && <aside className="td-ocr-warnings" aria-label="Scan review notes">
      <strong>Scan review notes</strong><ul>{source.warnings.map((warning, i) => <li key={i}>{warning}</li>)}</ul>
    </aside>}
    <div className={source ? 'td-split' : ''}>
      {source && <aside>
        {source.previews?.map((src, i) => <img key={i} alt={'Original bill page ' + (i + 1)} src={src} />)}
        <details><summary>Extracted text</summary><pre>{source.text}</pre></details>
      </aside>}
      <fieldset disabled={busy}>
        <div className="td-grid">
          <label>Bill type for CMHP<select aria-label="Bill type for CMHP" value={raw.kind}
            onChange={e => chooseKind(e.target.value)}>
            <option>Purchase</option><option>Sales</option>
          </select><small>Supplier bill received → Purchase. Bill issued by CMHP → Sales.</small></label>
          {field('party', kind === 'Purchase' ? 'Supplier ledger' : 'Customer ledger', { list: 'td-ledgers' })}
          {field('number', 'Invoice number')}
          {field('date', 'Invoice date', { type: 'date' })}
          {field('gstin', 'GSTIN (optional)', { maxLength: 15 })}
          <label>Tax treatment<select value={raw.tax} onChange={e => edit({ tax: e.target.value })}>
            <option value="Local">CGST + SGST</option><option>IGST</option><option value="None">No GST</option>
          </select></label>
          {field('round_off', 'Round-off ₹', { inputMode: 'decimal' })}
          {field('total', 'Printed total ₹ (optional)', { inputMode: 'decimal' })}
        </div>
        <div className="td-scroll"><table className="td-item-table">
          <thead><tr><th>Description</th><th>HSN/SAC</th><th>Batch</th><th>Mfg</th><th>Expiry</th><th>Pack</th><th>Qty</th><th>Unit</th><th>Rate ₹</th><th>GST %</th><th>Tax ₹</th><th>Amount ₹</th><th /></tr></thead>
          <tbody>{raw.items.map((item, i) => <tr key={i}>
            {['name', 'hsn', 'batch', 'mfg', 'expiry', 'pack', 'qty', 'unit', 'rate', 'gst'].map(key => <td key={key}>
              <input aria-label={(key === 'hsn' ? 'HSN/SAC' : key) + ' line ' + (i + 1)}
                inputMode={['qty', 'rate', 'gst'].includes(key) ? 'decimal' : 'text'}
                value={item[key] || ''} maxLength={key === 'name' ? 120 : 64} onChange={e => edit({ items: raw.items.map((v, j) =>
                  j === i ? { ...v, [key]: e.target.value } : v) })} />
            </td>)}
            <td>{formatINR(cents(Number(item.qty) * Number(item.rate) * Number(item.gst || 0) / 100))}</td>
            <td>{formatINR(cents(Number(item.qty) * Number(item.rate) * (1 + Number(item.gst || 0) / 100)))}</td>
            <td><button type="button" aria-label={'Remove line ' + (i + 1)} disabled={raw.items.length === 1}
              onClick={() => edit({ items: raw.items.filter((_, j) => i !== j) })}>×</button></td>
          </tr>)}</tbody>
        </table></div>
        <div className="td-nav"><Button variant="secondary" disabled={raw.items.length >= 100}
          onClick={() => edit({ items: [...raw.items, blankItem()] })}>+ Add line</Button>
          <small>Enter pre-tax rates. Use quantity 1 for a single accounting amount.</small></div>
        {bill.entries && <>
          <div className="td-summary"><span>Taxable {formatINR(bill.taxable)}</span>
            <span>GST {formatINR(Number(bill.cgst) + Number(bill.sgst) + Number(bill.igst))}</span>
            <strong>Net {formatINR(bill.total)}</strong></div>
          <Ledgers rows={[bill]} />
        </>}
        {bill.error || duplicate ? <p role="status">{bill.error || 'This reference is already in the Day Book.'}</p> :
          <label className="td-check"><input type="checkbox" checked={verified} onChange={e => setVerified(e.target.checked)} />
            I checked the party, date, taxes and total.</label>}
        <Button disabled={!!bill.error || duplicate || !verified} onClick={() => add([bill])}>Add voucher to Day Book</Button>
      </fieldset>
    </div>
  </div>
}

const newBankRow = () => ({ date: day, description: '', reference: '', amount: '', kind: 'Receipt', party: '', selected: false })

export function BankImport({ request, book, add }) {
  const [rows, setRows] = useState([newBankRow()])
  const [bank, setBank] = useState('QA Bank')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  async function read(file) {
    if (busy) return
    if (rows.some(r => r.reference || r.amount) && !window.confirm('Replace this bank review with another file?')) return
    setBusy(true)
    setNotice('Reading statement…')
    try {
      const data = await request('statement', { file, password })
      setRows(data.rows.map(row => {
        const text = row.description.toLowerCase()
        const contra = /cash withdrawal|cash deposit|atm wdl/.test(text)
        const party = contra ? 'QA Cash' : text.includes('bank charges') ? 'Bank Charges'
          : text.includes('qa supplier') ? 'QA Supplier' : text.includes('qa buyer') ? 'QA Buyer' : ''
        return { ...row, party, selected: false, kind: contra ? 'Contra' : Number(row.amount) < 0 ? 'Payment' : 'Receipt' }
      }))
      setNotice(data.rows.length + ' rows found. Review the statement and select the rows to add.')
    } catch (error) { setNotice(error.message) }
    finally { setPassword(''); setBusy(false) }
  }
  const seen = new Set(book.map(identity))
  const candidates = rows.map(row => {
    const bill = bankEntry(row, bank)
    if (!bill) return { error: 'Check fields' }
    if (seen.has(identity(bill))) return { error: 'Duplicate' }
    seen.add(identity(bill))
    return { bill }
  })
  const selected = candidates.flatMap(({ bill }, i) => bill && rows[i].selected ? [bill] : [])
  return <fieldset disabled={busy}>
    <div className="td-grid">
      <Field label="Bank ledger" list="td-ledgers" value={bank} change={value => {
        setBank(value); setRows(rows.map(r => ({ ...r, selected: false })))
      }} />
      <Field label="PDF password (if required)" value={password} type="password" autoComplete="off" change={setPassword} />
    </div>
    <div className="td-nav">
      <Upload label="Upload statement" accept=".csv,.xlsx,.pdf" read={read} busy={busy} />
      <a href="/tally-demo-bank.csv" download>Download sample CSV</a>
      <small>CSV, XLSX or text PDF · Up to 500 rows, 5 MB</small>
    </div>
    <small>Positive = deposit, negative = withdrawal. Use the bank reference. Choose Contra only for your own transfers.</small>
    {notice && <p role="status">{notice}</p>}
    <div className="td-scroll"><table><thead><tr>
      <th>Select</th><th>Date / Reference</th><th>Description / Amount ₹</th><th>Type / Counter ledger</th><th />
    </tr></thead><tbody>{rows.map((row, i) => {
      const update = values => setRows(rows.map((r, j) => i === j ? { ...r, selected: false, ...values } : r))
      const input = (key, type = 'text') => <input aria-label={key + ' row ' + (i + 1)} type={type}
        value={row[key]} placeholder={key} list={key === 'party' ? 'td-ledgers' : undefined}
        onChange={e => update({ [key]: e.target.value })} />
      return <tr key={i}>
        <td><input aria-label={'Select row ' + (i + 1)} type="checkbox" disabled={!candidates[i].bill}
          checked={!!candidates[i].bill && row.selected} onChange={e => update({ selected: e.target.checked })} />
          <small>{candidates[i].error}</small></td>
        <td>{input('date', 'date')}{input('reference')}</td>
        <td>{input('description')}{input('amount')}</td>
        <td><select aria-label={'Type row ' + (i + 1)} value={row.kind} onChange={e => update({ kind: e.target.value })}>
          <option>Receipt</option><option>Payment</option><option>Contra</option>
        </select>{input('party')}</td>
        <td><button type="button" aria-label={'Remove row ' + (i + 1)} onClick={() => setRows(rows.filter((_, j) => i !== j))}>×</button></td>
      </tr>
    })}</tbody></table></div>
    <div className="td-nav">
      <Button variant="secondary" disabled={rows.length >= 500} onClick={() => setRows([...rows, newBankRow()])}>+ Add row</Button>
      <Button disabled={!selected.length} onClick={() => add(selected)}>Add selected to Day Book ({selected.length})</Button>
    </div>
  </fieldset>
}

