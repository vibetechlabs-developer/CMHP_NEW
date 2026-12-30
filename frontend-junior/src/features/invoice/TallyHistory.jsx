import { useEffect, useState } from 'react'
import api from '../../api/axios'
import Modal from '../inventory/components/Modal'
import Button from '../../components/Button'

export default function TallyHistory({ base, close }) {
  const [query, setQuery] = useState({ page: 1 })
  const [result, setResult] = useState(null)
  const [failed, setFailed] = useState(false)
  const [verify, setVerify] = useState(null)
  const [ticket, setTicket] = useState('')
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  async function verifyVoucher() {
    setBusy(true); setMessage('')
    try {
      const { data } = await api.post(base + 'tally-review/', { action: 'verify', claim: verify, ticket })
      setMessage('Verified Tally voucher ' + data.voucher)
      setVerify(null); setTicket(''); setQuery(q => ({ ...q }))
    } catch (e) { setMessage(e.response?.data?.detail || 'Verification failed. Review Day Book.') }
    finally { setBusy(false) }
  }
  useEffect(() => {
    const controller = new AbortController()
    setResult(null)
    setFailed(false)
    api.get(base + 'tally-history/', { params: query, signal: controller.signal })
      .then(({ data }) => { if (!controller.signal.aborted) setResult(data) })
      .catch(() => { if (!controller.signal.aborted) setFailed(true) })
    return () => controller.abort()
  }, [base, query])

  return <Modal title="Tally sync history" onClose={close} maxWidth="800px"
    footer={<Button onClick={close}>Back</Button>}>
    <form style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }} onSubmit={event => {
      event.preventDefault()
      setQuery({ ...Object.fromEntries(new FormData(event.currentTarget)), page: 1 })
    }}>
      <input name="q" aria-label="Search" placeholder="Reference, party or trace ID" maxLength={120} />
      <input name="fy" aria-label="Financial year" placeholder="FY start" pattern="[0-9]{4}" size={6} />
      <select name="kind" aria-label="Voucher type"><option value="">All types</option>
        <option>Sales</option><option>Purchase</option><option>Receipt</option><option>Payment</option><option>Contra</option></select>
      <select name="status" aria-label="Posting status"><option value="">All statuses</option>
        <option>Unverified</option><option>Posted</option><option>Reconciled</option></select>
      <button type="submit">Search</button>
    </form>
    {failed ? <p role="alert">History unavailable. Check administrator access.</p> : !result ?
      <p role="status">Loading history…</p> : <>
      <p>{result.count} claims · Page {result.page} of {result.pages}</p>
      {result.results.map(row => <article key={row.id} style={{ borderTop: '1px solid #ccd5df', padding: '12px 0' }}>
        <strong>{row.company} · FY {row.fy} · {row.kind} {row.reference} · ₹{row.amount}</strong>
        <div>{row.party || 'Party unavailable'} · {row.status} {row.voucher} · {row.reconciliation}</div>
        {row.can_verify && <button disabled={busy} onClick={() => { setVerify(row.id); setMessage('') }}>
          Verify against Day Book</button>}
        <details><summary>Claim #{row.id} · Attempts and reviews</summary>
          <div>{row.correlation_id || 'Legacy record'}</div>
          {[...row.attempts, ...row.reviews].map((item, i) =>
            <div key={i}>{new Date(item.timestamp).toLocaleString()} · {item.event} {item.category} {item.cause} {item.ticket}</div>)}
        </details>
      </article>)}
      <Button disabled={result.page <= 1} onClick={() => setQuery({ ...query, page: result.page - 1 })}>Previous</Button>
      <Button disabled={result.page >= result.pages} onClick={() => setQuery({ ...query, page: result.page + 1 })}>Next</Button>
    </>}
    {verify && <form onSubmit={e => { e.preventDefault(); verifyVoucher() }}>
      <p>Read and verify the original voucher against live Tally. No voucher will be created.</p>
      <label>Finance ticket <input required pattern="[A-Z0-9-]{3,48}" value={ticket}
        onChange={e => setTicket(e.target.value)} /></label>
      <button disabled={busy}>Confirm verification</button>
      <button type="button" disabled={busy} onClick={() => setVerify(null)}>Cancel</button>
    </form>}
    {message && <p role="status">{message}</p>}
  </Modal>
}
