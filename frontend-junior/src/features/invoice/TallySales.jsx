import { useState } from 'react'
import api from '../../api/axios'
import Button from '../../components/Button'
import Modal from '../inventory/components/Modal'
import TallyHistory from './TallyHistory'
import TallySettings from './TallySettings'
import { formatINR } from '../../utils/formatters'

export default function TallySales({ companyId, admin }) {
  const [open, setOpen] = useState(false)
  return <>
    <Button variant="secondary" onClick={() => setOpen(true)}>Tally</Button>
    {open && <SalesPanel companyId={companyId} admin={admin} close={() => setOpen(false)} />}
  </>
}

function SalesPanel({ companyId, admin, close }) {
  const [historyOpen, setHistoryOpen] = useState(false)
  const [settings, setSettings] = useState(false)
  const [status, setStatus] = useState(null)
  const [rows, setRows] = useState([])
  const [id, setId] = useState('')
  const [preview, setPreview] = useState(null)
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState('')
  const [sample, setSample] = useState(null)
  const base = `/v1/companies/${companyId}/`
  const url = base + 'tally-sales/'
  const bill = preview?.bill

  async function act(action) {
    if (busy) return
    setBusy(action)
    setMessage('')
    setPreview(null)
    if (action === 'check') setSample(null)
    try {
      if (action === 'check') {
        setStatus(null)
        setRows([])
        setId('')
        const result = await api.get(url)
        setStatus(result.data)
        if (result.data.enabled && result.data.ready) {
          const history = await api.get(base + 'invoice-history/')
          setRows(history.data.results.filter(row => row.status === 'COMPLETED' && row.has_sheet))
        }
      } else {
        const source = sample ? { sample: true, qty: Number(sample.qty), rate: Number(sample.rate) } : { id: Number(id) }
        const { data } = await api.post(url, { action, ...source, token: preview?.token }, { timeout: 60000 })
        if (action === 'preview') setPreview(data)
        else if (typeof data?.voucher !== 'string' || !data.voucher.trim()) {
          setMessage('Result unknown. Check Tally Day Book before taking further action.')
        } else if (sample) {
          setSample(null)
          setStatus({ ...status, sample_result: 'Verified sample voucher ' + data.voucher })
        } else setMessage('Confirmed in Tally · Sales voucher ' + data.voucher)
      }
    } catch (err) {
      const detail = err.response?.data?.detail
      setMessage(typeof detail === 'string' ? detail : action === 'post'
        ? 'Result unknown. Check Tally Day Book before taking further action.'
        : 'Unable to complete the check. Verify the ERP server and access.')
    } finally {
      setBusy('')
    }
  }

  if (historyOpen && admin) return <TallyHistory base={base} close={() => setHistoryOpen(false)} />
  if (settings) return <TallySettings companyId={companyId} close={() => setSettings(false)}
    saved={() => { setSettings(false); act('check') }} />
  return <Modal title="Tally.ERP 9 · Sales" onClose={() => !busy && close()} maxWidth="620px"
    footer={<>
      <Button variant="secondary" disabled={!!busy} onClick={close}>Close</Button>
      {bill && <Button disabled={!!busy} onClick={() => act('post')}>{bill.sample ? 'Post test voucher' : 'Confirm & post'} {formatINR(bill.total)}</Button>}
    </>}>
    <div style={{ display: 'grid', gap: 16, padding: '8px 0', lineHeight: 1.55 }}>
      <div>
        <strong>Sales accounting only</strong>
        <p>Use the invoice issued at confirmed dispatch. No stock movements or ledger creation.</p>
      </div>
      <div style={{ padding: 16, borderRadius: 10, background: '#eff6ff', color: '#17365d' }}>
        <Button variant="secondary" disabled={!!busy} onClick={() => act('check')}>Check connection</Button>
        {admin && <Button disabled={!!busy} onClick={() => { setPreview(null); setSettings(true) }}>Tally Settings</Button>}
        {admin && <Button disabled={!!busy} onClick={() => { setPreview(null); setHistoryOpen(true) }}>Sync history</Button>}
        {status && <div role="status" style={{ marginTop: 10 }}>
          <strong>{status.code} → {status.company || 'Unmapped'}</strong>
          <div>{status.message}</div>
          {!status.enabled && <small>Posting disabled. Ask your ERP administrator to map the company and authorised operators.</small>}
        </div>}
      </div>
      {status?.sample && <section style={{ padding: 16, background: '#fff8e8', color: '#68400d', borderRadius: 10, display: 'grid', gap: 10 }}>
        <strong>Test company only · CMHP-DEMO-001</strong>
        {status.sample_result ? <div role="status">{status.sample_result} · Check Day Book for 1 April 2026.</div> : <>
          <div>Try a sales voucher without creating an ERP order. The final button writes once to CMHP PHARMA TEST.</div>
          {!sample ? <Button disabled={!!busy} onClick={() => {
            setPreview(null); setMessage(''); setSample({ qty: '20', rate: '70' })
          }}>Try a sample bill</Button> : <>
            <div>XYZ Medical · 1 April 2026 · TEST PRODUCT 001 · GST 0%</div>
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
              {['qty', 'rate'].map(key => <label key={key}>{key === 'qty' ? 'Quantity (NOS)' : 'Rate (₹)'}
                <input type="number" min="1" max="100" step="1" value={sample[key]} disabled={!!busy}
                  style={{ display: 'block', width: 126, borderRadius: 6, padding: 8, border: '1px solid #c7b997' }}
                  onChange={e => { setSample({ ...sample, [key]: e.target.value }); setPreview(null); setMessage('') }} />
              </label>)}
            </div>
            <strong>Total {formatINR(Number(sample.qty) * Number(sample.rate))}</strong>
            <div><Button disabled={!!busy} onClick={() => act('preview')}>Preview test bill</Button>
              <Button variant="secondary" disabled={!!busy} onClick={() => {
                setPreview(null); setSample(null); setMessage('')
              }}>Cancel sample</Button></div>
          </>}
        </>}
      </section>}
      {!sample && status?.ready && status.enabled && !busy && (rows.length ? <>
        <label>Completed invoice
          <select value={id} style={{ width: '100%', padding: 10 }} onChange={event => {
            setId(event.target.value); setPreview(null); setMessage('')
          }}>
            <option value="">Select an invoice…</option>
            {rows.map(row => <option key={row.id} value={row.id}>{row.number} · {row.customer} · {row.date}</option>)}
          </select>
        </label>
        <Button variant="secondary" disabled={!id} onClick={() => act('preview')}>Check ledgers &amp; preview</Button>
      </> : <p>No completed invoices with saved sheets.</p>)}
      {bill && <div>
        <strong>{bill.reference} · {bill.date} · {bill.company}</strong>
        <table className="inv-table"><thead><tr><th>Ledger</th><th>Debit</th><th>Credit</th></tr></thead>
          <tbody>{bill.entries.map(entry => <tr key={entry.role}>
            <td>{entry.ledger}</td><td>{Number(entry.amount) < 0 ? formatINR(-Number(entry.amount)) : '—'}</td>
            <td>{Number(entry.amount) > 0 ? formatINR(Number(entry.amount)) : '—'}</td>
          </tr>)}</tbody>
        </table>
        <small>Check each ledger. Confirmation creates a real sales voucher. Preview expires in 3 minutes.</small>
      </div>}
      {(busy || message) && <div role="status">{busy ? 'Working…' : message}</div>}
    </div>
  </Modal>
}
