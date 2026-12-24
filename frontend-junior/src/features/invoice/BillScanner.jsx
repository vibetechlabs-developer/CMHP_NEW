import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import Button from '../../components/Button'
import Modal from '../inventory/components/Modal'
import api from '../../api/axios'
import './BillScanner.css'

const emptyItem = () => ({ name: '', hsn: '', batch: '', mfg: '', expiry: '', pack: '', qty: '', unit: 'NOS', rate: '', disc: '0', gst: '0' })
const emptyBill = () => ({
  kind: 'Purchase', number: '', date: '', party: '', gstin: '', tax: 'None',
  total: '', round_off: '0', items: [emptyItem()],
})
const rupees = n => Number(n).toLocaleString('en-IN', { style: 'currency', currency: 'INR' })
const message = err => typeof err.response?.data?.detail === 'string' ? err.response.data.detail :
  'Could not complete this request. Check your connection and refresh history.'
const columns = { name: 'Description', hsn: 'HSN/SAC', batch: 'Batch', mfg: 'Mfg', expiry: 'Expiry', pack: 'Pack', qty: 'Qty', unit: 'Unit', rate: 'Rate ₹', gst: 'GST %' }

function scaled(value) {
  if (!/^\d{1,10}(\.\d{1,4})?$/.test(String(value))) return 0n
  const [whole, decimals = ''] = String(value).split('.')
  return BigInt(whole + decimals.padEnd(4, '0'))
}

const rounded = amount => (amount + 500000n) / 1000000n
function lineAmounts(item) {
  const taxable = rounded(scaled(item.qty) * scaled(item.rate))
  const tax = rounded(taxable * scaled(item.gst))
  return { taxable, tax, total: taxable + tax }
}

function calculate(bill) {
  let base = 0n, tax = 0n
  for (const item of bill.items) {
    const line = lineAmounts(item)
    base += line.taxable
    tax += line.tax
  }
  return { base: Number(base) / 100, tax: Number(tax) / 100,
    total: (Number(base + tax) + Math.round(100 * Number(bill.round_off))) / 100 }
}

export default function BillScanner({ companyId }) {
  const [open, setOpen] = useState(false)
  return <>
    <Button variant="secondary" onClick={() => setOpen(true)}>Scan Bill</Button>
    {open && createPortal(<Scanner companyId={companyId} close={() => setOpen(false)} />, document.body)}
  </>
}

function Scanner({ companyId, close }) {
  const url = `/v1/companies/${companyId}/invoice-scanner/`
  const [info, setInfo] = useState({ rows: [] })
  const [masters, setMasters] = useState({})
  const [bill, setBill] = useState(emptyBill)
  const [saved, setSaved] = useState(null)
  const [source, setSource] = useState(null)
  const [preview, setPreview] = useState(null)
  const [verified, setVerified] = useState(false)
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState('')
  const [history, setHistory] = useState(false)
  const [dirty, setDirty] = useState(false)
  const upload = useRef(null)
  const camera = useRef(null)
  const running = useRef(false)
  const totals = calculate(bill)
  const locked = !!saved && saved.status !== 'Draft'
  const reasons = !dirty && saved?.reasons?.length ? saved.reasons : []
  const outsideSample = info.education && !locked && bill.number && (
    bill.items.length !== 1 || bill.items[0]?.name !== 'TEST PRODUCT 001' ||
    bill.party !== (bill.kind === 'Sales' ? 'XYZ Medical' : 'ABC Pharma') ||
    bill.gstin || bill.items.some(item => Number(item.gst) > 0))

  async function refresh(signal, page = 1) {
    const { data } = await api.get(url, { signal, ...(page > 1 ? { params: { page } } : {}) })
    if (!signal?.aborted) setInfo(data)
  }
  useEffect(() => {
    const controller = new AbortController()
    api.get(url, { signal: controller.signal })
      .then(({ data }) => { if (!controller.signal.aborted) setInfo(data) })
      .catch(err => { if (!controller.signal.aborted) setNotice(message(err)) })
    return () => controller.abort()
  }, [url])

  function change(values) {
    setBill({ ...bill, ...values })
    setDirty(true)
    setPreview(null)
    setVerified(false)
    setNotice('')
  }
  function discard() {
    return !dirty || window.confirm('Discard unsaved changes to this bill?')
  }
  function load(row) {
    if (!discard()) return
    setSaved(row)
    setBill(row?.data || emptyBill())
    setPreview(null)
    setSource(null)
    setVerified(false)
    setNotice('')
    setDirty(false)
    setHistory(false)
  }
  async function run(operation, fn) {
    if (running.current) return
    running.current = true
    setBusy(operation)
    setNotice('')
    let postingId
    try { await fn(id => { postingId = id; setBusy('Posting') }) } catch (err) {
      setNotice(message(err))
      if (postingId) {
        setPreview(null)
        setVerified(false)
        try {
          const { data } = await api.get(url)
          setInfo(data)
          const latest = data.rows.find(x => x.id === postingId)
          if (latest && latest.status !== 'Draft') setSaved(latest)
        } catch { setNotice('Posting status unknown. Check Day Book and history before continuing.') }
      }
    } finally { running.current = false; setBusy('') }
  }
  function scan(e) {
    const file = e.target.files[0]
    e.target.value = ''
    if (!file || !discard()) return
    if (file.size > 12 * 1024 * 1024) { setNotice('Choose a file up to 12 MB.'); return }
    readDocument(file)
  }
  function readDocument(file) {
    run('Reading document', async () => {
      if (!file) {
        const response = await fetch('/tally-education-sample.png')
        if (!response.ok) throw new Error('Sample unavailable')
        file = new File([await response.blob()], 'sample.png', { type: 'image/png' })
      }
      setPreview(null)
      setVerified(false)
      setSaved(null)
      setSource(null)
      setBill(emptyBill())
      setDirty(false)
      const form = new FormData()
      form.append('file', file)
      form.append('action', 'scan')
      const { data } = await api.post(url, form, { timeout: 180000 })
      const taxed = data.items.some(x => Number(x.gst) > 0)
      const tax = /\bIGST\b/i.test(data.text) ? 'IGST' : taxed ? 'Local' : 'None'
      const warnings = [...(data.warnings || [])]
      if (data.items.some(x => Number(x.disc) > 0)) {
        warnings.push('A discount appears on the bill. Discount entry is not available here; check the invoice total and correct the bill details before saving.')
      }
      setSource({ ...data, warnings })
      setBill({ ...emptyBill(), kind: data.kind, party: data.party, date: data.date,
        number: data.number, gstin: data.gstin, total: data.total, tax, round_off: data.round_off || '0',
        items: data.items.length ? data.items.map(x => ({ ...emptyItem(), ...x, disc: '0' })) : [emptyItem()] })
      setDirty(true)
      setNotice('Compare the original with every field, especially party, GST and total.')
    })
  }
  function save(withPreview) {
    run(withPreview ? 'Checking Tally' : 'Saving', async markPosting => {
      setPreview(null)
      let row = saved
      if (dirty || !row) {
        const result = await api.post(url, { action: 'save', id: row?.id, version: row?.version, bill })
        row = result.data
        setSaved(row)
        setBill(row.data)
        setDirty(false)
        setInfo(old => ({ ...old, rows: [row, ...old.rows.filter(r => r.id !== row.id)].slice(0, 100) }))
      }
      if (!withPreview || row.reasons?.length) {
        setNotice(row.reasons?.length ? 'Draft saved. Use a separate dummy bill for Tally.' : 'Draft saved. Nothing has been sent to Tally.')
        if (row.reasons?.length) setNotice('Draft saved · ' + row.reasons.join(' · '))
        return
      }
      const result = await api.post(url, { action: 'preview', id: row.id, version: row.version }, { timeout: 60000 })
      if (info.education && verified) {
        const check = result.data.bill
        if (check.company !== info.company || Number(check.total) !== Number(bill.total) ||
            !result.data.token || row.data.number !== bill.number || row.data.party !== bill.party) {
          setNotice('Details changed. Review the saved draft before posting.')
          setVerified(false)
          return
        }
        return send(row, result.data.token, markPosting)
      }
      setPreview(result.data)
    })
  }
  function post() {
    run('Posting', markPosting => send(saved, preview.token, markPosting))
  }
  async function send(row, token, markPosting) {
      markPosting(row.id)
      const { data } = await api.post(url, { action: 'post', id: row.id, version: row.version,
        token, confirmed: verified }, { timeout: 90000 })
      setSaved(data)
      setInfo(old => ({ ...old, rows: old.rows.map(r => r.id === data.id ? data : r) }))
      setPreview(null)
      setVerified(false)
      setNotice('Posted to ' + info.company + ' · ' + data.voucher + ' · Day Book ' + bill.date)
  }
  const field = (key, title, type = 'text') => <label>{title}
    <input type={type} value={bill[key]} maxLength={120} onChange={e => change({ [key]: e.target.value })} />
  </label>
  const exit = () => { if (!busy && discard()) close() }
  function sample(kind) {
    if (!discard()) return
    const buy = kind === 'Purchase'
    const number = buy ? 'DEMO-101' : 'DEMO-SALE-101'
    const existing = info.rows.find(r => r.data.number === number && r.data.kind === kind)
    setSource(null)
    setPreview(null)
    setVerified(false)
    setHistory(false)
    setDirty(!existing)
    setSaved(existing || null)
    setBill(existing?.data || { ...emptyBill(), kind, party: buy ? 'ABC Pharma' : 'XYZ Medical',
      number, date: '2026-04-01', total: buy ? '5000' : '1400',
      items: [{ ...emptyItem(), name: 'TEST PRODUCT 001', unit: 'NOS', qty: buy ? '100' : '20', rate: buy ? '50' : '70' }] })
    setNotice(existing ? 'Opened existing sample.' : 'Separate dummy bill. Review before posting.')
  }
  function previewSaved(row) {
    if (!discard()) return
    setDirty(false)
    setSource(null)
    setPreview(null)
    setSaved(row)
    setBill(row.data)
    setHistory(false)
    setVerified(false)
    run('Checking Tally', async () => {
      const result = await api.post(url, { action: 'preview', id: row.id, version: row.version }, { timeout: 60000 })
      setPreview(result.data)
      setNotice('Check the bill and tick verification to confirm the test entry.')
    })
  }
  return <Modal className="bill-scan" maxWidth="1480px" title={info.education ? 'Invoice review · Tally Educational pilot' : 'Invoice scanner'} onClose={exit}
    subheader={info.code ? info.code + ' → ' + (info.company || 'Tally not mapped') : 'Loading company…'}
    footer={<div className="scan-footer">
      <div role="status">{busy ? busy + '…' : outsideSample && (!notice || notice.startsWith('Compare the original') || notice.startsWith('Draft saved'))
        ? (dirty ? '' : 'Draft saved. ') + 'ERP demo only accepts the zero-GST sample. Keep this bill unchanged. Use Scan sample bill to test posting.'
        : notice}</div>
      <Button variant="secondary" disabled={!!busy} onClick={exit}>Close</Button>
      {!history && !locked && <>
        {info.education && <label className="scan-verify"><input type="checkbox" disabled={!!busy} checked={verified}
          onChange={e => setVerified(e.target.checked)}/> I checked this bill</label>}
        <Button variant="secondary" disabled={!!busy} onClick={() => save(false)}>Save draft</Button>
        {preview ? <Button disabled={!verified || !!busy} onClick={post}>Push to Tally · {rupees(preview.bill.total)}</Button> :
          <Button disabled={!verified || !!busy || !info.enabled || reasons.length > 0 || !!outsideSample} onClick={() => save(true)}>{info.education ? 'Push to Tally' : 'Preview entry'}</Button>}
      </>}
    </div>}>
    <div className="scan-tools">
      <Button variant="secondary" disabled={!!busy} onClick={() => load(null)}>New bill</Button>
      {info.education && <>
        <Button disabled={!!busy} onClick={() => { if (discard()) readDocument() }}>Scan sample bill</Button>
        <Button disabled={!!busy} onClick={() => sample('Purchase')}>Try a sample · Purchase</Button>
        <Button variant="secondary" disabled={!!busy} onClick={() => sample('Sales')}>Sample sale</Button>
        <a href="/tally-education-sample.png" download>Download sample bill (PNG)</a>
      </>}
      <Button variant="secondary" disabled={!!busy} onClick={() => {
        if (!history) run('Loading history', async () => { await refresh(); setHistory(true) })
        else setHistory(false)
      }}>{history ? 'Back to bill' : 'Scan history'}</Button>
      <small>Accounting only · No ERP stock or dispatch changes</small>
    </div>
    {info.education && <div className="scan-pilot"><b>CMHP PHARMA TEST</b> · Scan or upload → Check the entry → Push to Tally. Your draft saves automatically when you push.
      <details><summary>Which bills can I push?</summary>Use the sample or one TEST PRODUCT 001 line in whole NOS, ABC Pharma for purchases or XYZ Medical for sales. Use day 01 or 02 of FY 2026–27, zero GST, no GSTIN, discount or round off. Other bills are draft only.</details></div>}
    {history ? <div className="scan-history">
      <h3>Review history</h3>
      {info.pages > 1 && <div>
        <Button disabled={!!busy || info.page <= 1} onClick={() => run('Loading', () => refresh(undefined, info.page - 1))}>Previous</Button>
        <span> Page {info.page} of {info.pages} </span>
        <Button disabled={!!busy || info.page >= info.pages} onClick={() => run('Loading', () => refresh(undefined, info.page + 1))}>Next</Button>
      </div>}
      {!info.rows.length && <p>No scanned bills saved for this company.</p>}
      {info.rows.map(r => <div className="scan-history-row" key={r.id}>
        <b>{r.data.kind} · {r.data.number}</b><span>{r.data.date} · {r.data.party}</span>
        <span>{rupees(r.data.total)}</span><strong>{r.status} {r.voucher}</strong>
        <Button disabled={!!busy} variant="secondary" onClick={() => load(r)}>View</Button>
        {r.status === 'Draft' && info.enabled && (r.reasons?.length ?
          <small>Draft only · {r.reasons.join(' · ')}</small> :
          <Button disabled={!!busy} onClick={() => previewSaved(r)}>Push to Tally</Button>)}
      </div>)}
    </div> : <div className="scan-layout">
      <aside>
        <input ref={upload} hidden type="file" accept="image/jpeg,image/png,application/pdf" onChange={scan}/>
        <input ref={camera} hidden type="file" accept="image/*" capture="environment" onChange={scan}/>
        <div className="scan-tools">
          <Button disabled={!!busy} onClick={() => upload.current.click()}>Upload bill</Button>
          <Button variant="secondary" disabled={!!busy} onClick={() => camera.current.click()}>Camera</Button>
        </div>
        {source ? <>
          {source.previews?.map((image, i) => <img key={i} src={image} alt={'Bill page ' + (i+1)} />)}
          {source.warnings.map((text, i) => <p key={i}>{text}</p>)}
          <details><summary>Extracted text</summary><pre>{source.text}</pre></details>
        </> : <p>{saved ? 'Saved values only. Original images are not retained.' :
          'Upload a JPG, PNG or PDF, or take a photo. One invoice per file, up to 12 MB. Check the extracted details before posting.'}</p>}
      </aside>
      <div>
        <fieldset disabled={!!busy || locked}>
          <div className="scan-fields">
            <label>Voucher type<select value={bill.kind} onChange={e => change({ kind: e.target.value,
              party: (e.target.value === 'Sales' ? source?.customer : source?.supplier) || '', gstin: '' })}>
              <option>Purchase</option><option>Sales</option>
            </select></label>
            {field('number', 'Invoice number')}
            {field('date', 'Invoice date', 'date')}
            <label>Party ledger<input list="scan-ledgers" value={bill.party} onChange={e => change({ party: e.target.value })}/></label>
            <datalist id="scan-ledgers">{masters[bill.kind]?.map(name => <option value={name} key={name}/>)}</datalist>
            {field('gstin', 'Party GSTIN (optional)')}
            <label>GST split<select value={bill.tax} onChange={e => change({ tax: e.target.value })}>
              <option value="None">No GST</option><option value="Local">CGST + SGST</option><option>IGST</option>
            </select></label>
          </div>
          <button className="scan-link" type="button" disabled={!info.enabled} onClick={() => run('Loading ledgers', async () => {
            const { data } = await api.get(url + '?masters=1')
            setMasters(data)
            setNotice('Choose the matching Tally ledger. ' + data[bill.kind].length + ' available.')
          })}>Fetch party ledgers</button>
          {masters[bill.kind] && <div className="scan-fields"><label>Matching Tally ledger
            <select value={masters[bill.kind].includes(bill.party) ? bill.party : ''}
              onChange={e => { if (e.target.value) change({ party: e.target.value }) }}>
              <option value="">Choose the exact party…</option>
              {masters[bill.kind].map(name => <option key={name}>{name}</option>)}
            </select>
          </label></div>}
          <div className="scan-item-list">{bill.items.map((item, i) => <section className="scan-item-card" key={i}>
            <div className="scan-item-heading"><strong>Invoice line {i + 1}</strong>
              <button type="button" aria-label={'Remove line '+(i+1)} disabled={bill.items.length === 1}
                onClick={() => change({ items: bill.items.filter((_, j) => i !== j) })}>Remove line</button>
            </div>
            <div className="scan-item-fields">{Object.entries(columns).map(([k, title]) => <label key={k} className={k === 'name' ? 'scan-item-description' : ''}>{title}
              <input aria-label={title+' '+(i+1)} inputMode={['qty', 'rate', 'gst'].includes(k) ? 'decimal' : 'text'} value={item[k] || ''}
                onChange={e => change({ items: bill.items.map((r,j) => i === j ? { ...r, [k]: e.target.value } : r) })}/>
            </label>)}</div>
            <div className="scan-item-computed"><span>Tax amount <b>{rupees(Number(lineAmounts(item).tax) / 100)}</b></span>
              <span>Line total <b>{rupees(Number(lineAmounts(item).total) / 100)}</b></span></div>
          </section>)}</div>
          <button className="scan-link" type="button" onClick={() => change({ items: [...bill.items, emptyItem()] })}>＋ Add item</button>
          <div className="scan-fields">{field('round_off','Round off ₹')}{field('total','Printed total ₹')}</div>
          <div className="scan-totals">Taxable {rupees(totals.base)} · GST {rupees(totals.tax)}<b>Total {rupees(totals.total)}</b></div>
          {!locked && !info.education && <label className="scan-verify"><input type="checkbox" checked={verified} onChange={e => { setVerified(e.target.checked); if (!e.target.checked) setPreview(null) }}/> I verified the party, date, tax and amounts against the bill</label>}
          {reasons.length > 0 && <p>Draft only · {reasons.join(' · ')}</p>}
        </fieldset>
        {!info.enabled && <p>Posting disabled. Check company mapping and operator permissions in Tally Settings.</p>}
        {saved && <p><b>{saved.status} {saved.voucher}</b> {saved.destination} {locked && saved.status !== 'Posted' && '· Check Day Book. Do not resend.'}</p>}
        {preview && <div className="scan-preview">
          <strong>{preview.bill.company} · {bill.kind} · {bill.number}</strong>
          {preview.bill.entries.map(x => <div key={x.role}>{x.ledger} · {Number(x.amount) < 0 ? 'Dr' : 'Cr'} {rupees(Math.abs(x.amount))}</div>)}
          <small>Push to Tally creates an accounting voucher. Check the destination and ledgers first.</small>
        </div>}
      </div>
    </div>}
  </Modal>
}
