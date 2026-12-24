import { useEffect, useState } from 'react'
import api from '../../api/axios'
import Button from '../../components/Button'
import Modal from '../inventory/components/Modal'
import TallyHistory from './TallyHistory'
import TallySettings from './TallySettings'
import { formatINR } from '../../utils/formatters'

export default function TallySales({ companyId, admin }) {
  const [open, setOpen] = useState(false)
  return <>
    <Button variant="secondary" onClick={() => setOpen(true)}>Tally Sales</Button>
    {open && <SalesPanel companyId={companyId} admin={admin} close={() => setOpen(false)} />}
  </>
}

function SalesPanel({ companyId, admin, close }) {
  const [panel, setPanel] = useState('')
  const [status, setStatus] = useState(null)
  const [rows, setRows] = useState([])
  const [id, setId] = useState('')
  const [eligibility, setEligibility] = useState(null)
  const [preview, setPreview] = useState(null)
  const [confirmed, setConfirmed] = useState(false)
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState('')
  const base = `/v1/companies/${companyId}/`
  const url = base + 'tally-sales/'
  const bill = preview?.bill

  useEffect(() => {
    setEligibility(null)
    if (!id) return
    const row = rows.find(item => String(item.id) === id)
    if (!row || row.status !== 'COMPLETED' || !row.has_sheet) {
      setEligibility({ eligible: false, reason: 'A completed invoice with a saved sheet is required.' })
      return
    }
    const controller = new AbortController()
    api.get(url + 'eligibility/' + id + '/', { signal: controller.signal })
      .then(({ data }) => { if (!controller.signal.aborted) setEligibility(data) })
      .catch(() => {
        if (!controller.signal.aborted) setEligibility({
          eligible: false, reason: 'Unable to verify confirmed dispatch evidence. Refresh and try again.',
        })
      })
    return () => controller.abort()
  }, [id, rows, url])

  async function check() {
    if (busy) return
    setBusy('check'); setMessage(''); setStatus(null); setRows([]); setId('')
    setPreview(null); setConfirmed(false)
    try {
      const { data } = await api.get(url)
      setStatus(data)
      if (data.enabled && data.ready) {
        const history = await api.get(base + 'invoice-history/')
        setRows(history.data.results)
      }
    } catch {
      setMessage('Unable to check the connection or load saved invoice history.')
    } finally { setBusy('') }
  }

  async function act(action) {
    if (busy || !eligibility?.eligible || (action === 'post' && (!preview || !confirmed))) return
    setBusy(action); setMessage(''); setConfirmed(false)
    if (action === 'preview') setPreview(null)
    try {
      const { data } = await api.post(url, { action, id: Number(id), token: preview?.token }, { timeout: 60000 })
      if (action === 'preview') setPreview(data)
      else {
        setPreview(null)
        setEligibility({ eligible: false, reason: 'Check Tally Day Book before any further attempt.' })
        setMessage(typeof data?.voucher === 'string' && data.voucher.trim()
          ? 'Confirmed in Tally · Sales voucher ' + data.voucher
          : 'Result unknown. Check Tally Day Book before taking further action.')
      }
    } catch (err) {
      setPreview(null)
      const detail = err.response?.data?.detail
      setMessage(action === 'post' ? 'Posting could not be confirmed. Check Tally Day Book before retrying.'
        : typeof detail === 'string' ? detail : 'Preview failed. Check the invoice and Tally settings.')
      if (action === 'post') setEligibility({ eligible: false, reason: 'Reconcile the posting attempt before retrying.' })
    } finally { setBusy('') }
  }

  if (panel === 'history') return <TallyHistory base={base} close={() => setPanel('')} />
  if (panel === 'settings') return <TallySettings companyId={companyId} close={() => setPanel('')}
    saved={() => { setPanel(''); check() }} />
  return <Modal title="Tally Sales · ERP 9" onClose={() => !busy && close()} maxWidth="620px"
    footer={<>
      <Button variant="secondary" disabled={!!busy} onClick={close}>Close</Button>
      {bill && <Button disabled={!!busy || !confirmed || !eligibility?.eligible} onClick={() => act('post')}>
        Confirm &amp; post {formatINR(bill.total)}
      </Button>}
    </>}>
    <div style={{ display: 'grid', gap: 16, padding: '8px 0', lineHeight: 1.55 }}>
      <p>Preview a saved, dispatch-confirmed invoice. Posting creates a real accounting Sales voucher.</p>
      <div>
        <Button variant="secondary" disabled={!!busy} onClick={check}>Check connection</Button>
        {admin && <Button disabled={!!busy} onClick={() => { setPreview(null); setPanel('settings') }}>Tally Settings</Button>}
        {admin && <Button disabled={!!busy} onClick={() => { setPreview(null); setPanel('history') }}>Sync history</Button>}
        {status && <div role="status"><strong>{status.code} → {status.company || 'Unmapped'}</strong>
          <div>{status.message}</div>
          {!status.enabled && <small>Posting disabled. Ask an administrator to configure posting access.</small>}
        </div>}
      </div>
      {status?.ready && status.enabled && <>
        {rows.length ? <label>Saved invoice
          <select value={id} style={{ width: '100%', padding: 10 }} disabled={!!busy} onChange={event => {
            setId(event.target.value); setEligibility(null); setPreview(null); setConfirmed(false); setMessage('')
          }}>
            <option value="">Select an invoice…</option>
            {rows.map(row => <option key={row.id} value={row.id}>{row.number || 'Draft'} · {row.customer} · {row.date}</option>)}
          </select>
        </label> : <p>No saved invoices found.</p>}
        {id && <p role="status">{eligibility?.reason || 'Checking dispatch evidence…'}</p>}
        {id && eligibility?.eligible && <Button variant="secondary" disabled={!!busy}
          onClick={() => act('preview')}>Check ledgers &amp; preview</Button>}
      </>}
      {bill && <div>
        <strong>{bill.reference} · {bill.date} · {bill.company}</strong>
        <table className="inv-table"><thead><tr><th>Ledger</th><th>Debit</th><th>Credit</th></tr></thead>
          <tbody>{bill.entries.map(entry => <tr key={entry.role}>
            <td>{entry.ledger}</td><td>{Number(entry.amount) < 0 ? formatINR(-Number(entry.amount)) : '—'}</td>
            <td>{Number(entry.amount) > 0 ? formatINR(Number(entry.amount)) : '—'}</td>
          </tr>)}</tbody>
        </table>
        <small>Preview expires in 3 minutes.</small>
        <label><input type="checkbox" checked={confirmed} onChange={e => setConfirmed(e.target.checked)} />
          {' '}I checked the company, invoice and ledger entries.</label>
      </div>}
      {(busy || message) && <div role="status">{busy ? 'Working…' : message}</div>}
    </div>
  </Modal>
}
