import { useEffect, useState } from 'react'
import api from '../../api/axios'
import Button from '../../components/Button'
import Modal from '../inventory/components/Modal'
import TallyHistory from './TallyHistory'
import TallySettings from './TallySettings'
import { formatINR } from '../../utils/formatters'
import './TallySales.css'

const requestOptions = { timeout: 120000 }
const money = value => formatINR(Number(value || 0))
const detail = error => typeof error.response?.data?.detail === 'string'
  ? error.response.data.detail : 'Unable to validate with Tally. Refresh the connection and scan again.'

export default function TallySales({ companyId, admin }) {
  const [open, setOpen] = useState(false)
  return <>
    <Button variant="secondary" onClick={() => setOpen(true)}>Live Tally Sales</Button>
    {open && <SalesWorkspace companyId={companyId} admin={admin} close={() => setOpen(false)} />}
  </>
}

export function SalesWorkspace({ companyId, admin, close, embedded = false, onBusyChange }) {
  const [panel, setPanel] = useState('')
  const [connection, setConnection] = useState(null)
  const [rows, setRows] = useState([])
  const [selected, setSelected] = useState([])
  const [reviews, setReviews] = useState([])
  const [results, setResults] = useState([])
  const [confirmed, setConfirmed] = useState(false)
  const [busy, setBusy] = useState('')
  const [progress, setProgress] = useState([0, 0])
  const [message, setMessage] = useState('')
  const base = '/v1/companies/' + companyId + '/'
  const url = base + 'live-tally-sales/'
  const companyName = typeof connection?.company === 'string' ? connection.company.trim() : ''
  const connected = Boolean(connection?.ready && companyName)
  const canScan = connected && connection?.enabled
  const eligible = rows.filter(row => row.status === 'eligible')
  const picked = selected.length > 0 && selected.every(id => eligible.some(row => row.id === id))

  useEffect(() => {
    if (!embedded) return
    const controller = new AbortController()
    api.get(url, { signal: controller.signal, timeout: 25000 })
      .then(({ data }) => { if (!controller.signal.aborted) setConnection(data) })
      .catch(error => {
        if (!controller.signal.aborted) setConnection({ ready: false, message: detail(error) })
      })
    return () => controller.abort()
  }, [embedded, url])

  useEffect(() => {
    onBusyChange?.(Boolean(busy))
  }, [busy, onBusyChange])
  useEffect(() => () => onBusyChange?.(false), [onBusyChange])

  function resetReview() {
    setReviews([]); setConfirmed(false); setResults([])
  }
  async function check() {
    if (busy) return
    setBusy('connection'); setMessage(''); setConnection(null)
    setRows([]); setSelected([]); resetReview()
    try {
      const { data } = await api.get(url)
      setConnection(data)
    } catch (error) {
      setConnection({ ready: false, message: detail(error) })
    } finally { setBusy('') }
  }

  async function previewInvoice(id) {
    const { data } = await api.post(url, { action: 'preview', id }, requestOptions)
    if (!data?.token || !companyName || data?.bill?.company !== companyName || !Array.isArray(data.bill.entries)) {
      throw new Error('The live company preview could not be verified.')
    }
    return data
  }

  async function scan() {
    if (busy || !canScan) return
    setBusy('scan'); setMessage(''); setRows([]); setSelected([]); resetReview(); setProgress([0, 0])
    try {
      const { data } = await api.get(base + 'invoice-history/')
      const invoices = Array.isArray(data.results) ? data.results : []
      setProgress([0, invoices.length])
      for (let index = 0; index < invoices.length; index++) {
        const row = invoices[index]
        let result = { ...row, status: 'blocked', reason: 'A completed invoice with a saved sheet is required.' }
        if (row.status === 'COMPLETED' && row.has_sheet && Number.isSafeInteger(row.id) && row.id > 0) {
          try {
            const { data: state } = await api.get(url, { params: { invoice_id: row.id } })
            result = { ...row, ...state }
            if (state.status === 'pending') {
              await previewInvoice(row.id)
              result = { ...row, status: 'eligible', reason: 'Dispatch, finance, ledgers and duplicate checks passed.' }
            }
          } catch (error) {
            const category = error.response?.data?.category
            result = { ...row, status: category === 'DUPLICATE_REFERENCE' ? 'blocked' :
              (category?.startsWith('CONNECTION') ? 'failed' : 'blocked'), reason: detail(error) }
          }
        }
        setRows(prev => [...prev, result])
        setProgress([index + 1, invoices.length])
      }
      if (!invoices.length) setMessage('No saved invoices found.')
    } catch (error) { setMessage(detail(error)) }
    finally { setBusy('') }
  }

  function toggle(id) {
    if (busy || !eligible.some(row => row.id === id)) return
    setSelected(prev => prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id])
    resetReview()
  }

  async function review() {
    if (busy || !canScan || !picked) return
    setBusy('review'); setMessage(''); resetReview(); setProgress([0, selected.length])
    const next = []
    try {
      for (const id of selected) {
        const preview = await previewInvoice(id)
        next.push({ id, ...preview })
        setProgress([next.length, selected.length])
      }
      setReviews(next)
    } catch (error) { setMessage('Review stopped. ' + detail(error)) }
    finally { setBusy('') }
  }

  async function push() {
    if (busy || !canScan || !confirmed || !picked || reviews.length !== selected.length) return
    setBusy('push'); setConfirmed(false); setMessage(''); setResults([]); setProgress([0, reviews.length])
    let stopped = false
    for (let index = 0; index < reviews.length; index++) {
      const item = reviews[index]
      let result
      if (stopped) {
        result = { id: item.id, status: 'Not attempted', reason: 'Batch stopped for reconciliation or review.' }
      } else {
        let fresh
        try {
          fresh = await previewInvoice(item.id)
          if (JSON.stringify(fresh.bill) !== JSON.stringify(item.bill)) {
            throw new Error('Invoice changed after review.')
          }
        } catch (error) {
          result = { id: item.id, status: 'Blocked', reason: 'Preview changed or failed. Scan and review again.' }
          stopped = true
        }
        if (!stopped) {
          try {
            const { data } = await api.post(url, { action: 'post', id: item.id, token: fresh.token }, requestOptions)
            if (typeof data?.voucher !== 'string' || !data.voucher.trim()) throw new Error('Unverified result')
            result = { id: item.id, status: 'Posted', reason: 'Tally voucher ' + data.voucher }
          } catch (error) {
            result = { id: item.id, status: 'Reconcile', reason: 'Posting could not be confirmed. Check Tally Day Book. Do not retry.' }
            stopped = true
          }
        }
      }
      setResults(prev => [...prev, { ...result, reference: item.bill.reference }])
      setProgress([index + 1, reviews.length])
    }
    setReviews([]); setSelected([])
    setRows(prev => prev.map(row => selected.includes(row.id)
      ? { ...row, status: 'blocked', reason: 'Scan again to refresh posting status.' } : row))
    setBusy('')
  }

  if (panel === 'history') return <TallyHistory base={base} close={() => setPanel('')} />
  if (panel === 'settings') return <TallySettings companyId={companyId} close={() => setPanel('')}
    saved={() => { setPanel(''); setConnection(null); setRows([]); setSelected([]); resetReview() }} />

  const wrong = connection?.category === 'COMPANY_NOT_FOUND' || connection?.category === 'COMPANY_MISMATCH'
  const label = busy === 'connection' ? 'Checking' : connected ? 'Connected' : wrong ? 'Wrong company' : 'Disconnected'
  const content = <div className="live-sales">
    <section className="ls-section">
      <div className="ls-heading"><div><small>STEP 1 · {embedded ? 'POSTING ACCESS' : 'CONNECTION'}</small><h3>{embedded ? 'Sales posting access' : label}</h3></div>
        <Button variant="secondary" disabled={!!busy} onClick={check}>{embedded ? 'Check posting access' : 'Refresh connection'}</Button></div>
      <p role="status">{connection?.message || 'Check the open Tally company before scanning.'}</p>
      {connected && !connection.enabled && <p>Posting access is not configured for this operator.</p>}
      {admin && <div className="ls-actions">
        <Button variant="secondary" disabled={!!busy} onClick={() => setPanel('settings')}>Tally Settings</Button>
        <Button variant="secondary" disabled={!!busy} onClick={() => setPanel('history')}>Sync history</Button>
      </div>}
    </section>
    <section className="ls-section">
      <div className="ls-heading"><div><small>STEP 2 · SCAN & VALIDATE</small><h3>Saved Sales Invoices</h3></div>
        <Button disabled={!!busy || !canScan} onClick={scan}>Scan invoices</Button></div>
      <p>Checks dispatch evidence, finance approval, live ledgers, totals and duplicate references.</p>
      {busy && busy !== 'connection' && <div role="status">{busy} · {progress[0]} / {progress[1]}
        <progress value={progress[0]} max={progress[1] || 1} /></div>}
      {rows.length > 0 && <>
        <p className="ls-counts">{rows.length} scanned · {eligible.length} eligible · {' '}
          {rows.filter(row => row.status === 'posted').length} posted · {' '}
          {rows.filter(row => row.status === 'blocked').length} blocked · {' '}
          {rows.filter(row => row.status === 'failed').length} failed</p>
        <label><input type="checkbox" checked={eligible.length > 0 && selected.length === eligible.length}
          disabled={!!busy || !eligible.length} onChange={e => {
            setSelected(e.target.checked ? eligible.map(row => row.id) : []); resetReview()
          }} /> Select all eligible ({eligible.length})</label>
        <div className="ls-scroll"><table><thead><tr><th>Select</th><th>Invoice</th><th>Date</th>
          <th>Customer</th><th>Amount</th><th>Status / reason</th></tr></thead>
          <tbody>{rows.map(row => <tr key={row.id}><td><input type="checkbox"
            aria-label={'Select ' + (row.number || row.id)} checked={selected.includes(row.id)}
            disabled={!!busy || row.status !== 'eligible'} onChange={() => toggle(row.id)} /></td>
            <td>{row.number || '—'}</td><td>{row.date}</td><td>{row.customer || '—'}</td>
            <td>{money(row.total)}</td><td><strong className={'ls-badge ls-' + row.status}>{row.status}</strong>
              <div>{row.reason}{row.voucher ? ' · ' + row.voucher : ''}</div></td></tr>)}</tbody></table></div>
        <Button disabled={!!busy || !picked || !canScan} onClick={review}>Review selected ({selected.length})</Button>
      </>}
    </section>
    {reviews.length > 0 && <section className="ls-section">
      <small>STEP 3 · PREVIEW & CONFIRM</small><h3>Sales voucher review</h3>
      <p>Posting creates real accounting vouchers in {companyName}. Stock-item lines are not created.</p>
      {reviews.map(({ id, bill }) => <details key={id} open><summary>{bill.reference} · {bill.date} · {money(bill.total)}</summary>
        <p>{bill.party} · {bill.company}</p>
        <div className="ls-scroll"><table><thead><tr><th>Ledger</th><th>Debit</th><th>Credit</th></tr></thead>
          <tbody>{bill.entries.map(entry => <tr key={entry.role}><td>{entry.ledger}</td>
            <td>{Number(entry.amount) < 0 ? money(-Number(entry.amount)) : '—'}</td>
            <td>{Number(entry.amount) > 0 ? money(entry.amount) : '—'}</td></tr>)}</tbody></table></div>
      </details>)}
      <label><input type="checkbox" checked={confirmed} disabled={!!busy}
        onChange={e => setConfirmed(e.target.checked)} /> I checked the company, invoices and ledger entries.</label>
      <Button disabled={!!busy || !confirmed || !canScan} onClick={push}>Push to Live Tally</Button>
    </section>}
    {results.length > 0 && <section className="ls-section"><small>STEP 4 · POSTING RESULTS</small>
      <h3>Results</h3>{results.map(result => <p key={result.id}><strong>{result.reference || 'Invoice ' + result.id} · {result.status}</strong> · {result.reason}</p>)}
    </section>}
    {message && <p role="status">{message}</p>}
  </div>
  if (embedded) return content
  return <Modal title="Tally Sales · Live Company" subheader={(companyName || 'Company-specific Tally mapping') + ' · Production accounting'}
    size="workspace" onClose={() => !busy && close()}
    footer={<Button variant="secondary" disabled={!!busy} onClick={close}>Close</Button>}>{content}</Modal>
}
