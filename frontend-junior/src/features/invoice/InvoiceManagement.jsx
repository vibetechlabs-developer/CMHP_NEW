import { useEffect, useState } from 'react'
import api from '../../api/axios'
import Modal from '../inventory/components/Modal'
import Button from '../../components/Button'
import { computeSheetGrandTotal } from './invoiceService'

export function InvoiceManagement({ companyId, documentId, mode, close, changed }) {
  const url = `/v1/companies/${companyId}/invoice-management/${documentId}/`
  const [doc, setDoc] = useState(null)
  const [sheet, setSheet] = useState(null)
  const [reason, setReason] = useState('')
  const [confirm, setConfirm] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  useEffect(() => {
    const controller = new AbortController()
    api.get(url, { signal: controller.signal }).then(({ data }) => {
      if (!controller.signal.aborted) { setDoc(data); setSheet(data.data?.sheetData) }
    }).catch(() => { if (!controller.signal.aborted) setError('Unable to load invoice.') })
    return () => controller.abort()
  }, [url])
  const allowed = mode === 'correction' ? !doc?.editable : doc?.editable
  function updateLine(index, key, value) {
    setSheet(s => ({ ...s, lines: s.lines.map((line, i) => i === index ? { ...line, [key]: value } : line) }))
  }
  function editedData() {
    const clean = { ...sheet, finalTotalAfterTax: undefined, rounding_off_override: '' }
    return { ...doc.data, sheetData: clean, total: computeSheetGrandTotal(clean) }
  }
  async function save() {
    if (!doc || !reason.trim() || !confirm || !allowed) return
    setBusy(true); setError('')
    try {
      const body = { version: doc.version, reason: reason.trim() }
      if (mode === 'edit') await api.patch(url, { ...body, data: editedData() })
      else if (mode === 'delete') await api.delete(url, { data: body })
      else await api.post(url, { ...body, action: mode })
      changed(); close()
    } catch (e) {
      setError(e.response?.data?.detail || 'Invoice could not be saved. Check the values and reload if it changed.')
    } finally { setBusy(false) }
  }
  const title = { edit: 'Edit invoice', delete: 'Delete invoice', correction: 'Request reconciliation',
    submit: 'Submit invoice', approve: 'Approve invoice' }[mode]
  return <Modal title={title} onClose={() => !busy && close()} maxWidth="850px" footer={<>
    <Button variant="secondary" disabled={busy} onClick={close}>Cancel</Button>
    <Button disabled={busy || !allowed || !reason.trim() || !confirm || (mode === 'edit' && !sheet)}
      onClick={save}>{busy ? 'Saving…' : title}</Button>
  </>}>
    {!doc && !error && <p role="status">Loading invoice…</p>}
    {doc && !allowed && <p role="alert">This action is unavailable. Check the invoice status.</p>}
    {doc && mode === 'edit' && sheet && <div style={{ display: 'grid', gap: 12 }}>
      <label>Invoice date <input value={sheet.invoice_date || ''} onChange={e => setSheet({ ...sheet, invoice_date: e.target.value })} /></label>
      {(sheet.lines || []).map((line, i) => <fieldset key={i}>
        <legend>Item {i + 1}</legend>
        {['description', 'hsn', 'qty', 'rate', 'cgst_rate', 'sgst_rate'].map(key =>
          <label key={key} style={{ display: 'inline-grid', margin: 4 }}>{key.replaceAll('_', ' ')}
            <input value={line[key] ?? ''} onChange={e => updateLine(i, key, e.target.value)} /></label>)}
        <button type="button" disabled={sheet.lines.length <= 1}
          onClick={() => setSheet({ ...sheet, lines: sheet.lines.filter((_, n) => n !== i) })}>Remove item</button>
      </fieldset>)}
      <button type="button" onClick={() => setSheet({ ...sheet, lines: [...sheet.lines,
        { description: '', hsn: '', qty: '1', rate: '0', cgst_rate: '0', sgst_rate: '0' }] })}>Add item</button>
      <strong>Calculated total · ₹{editedData().total}</strong>
    </div>}
    {mode === 'delete' && <p>This removes the invoice from active use. Its history will be retained.</p>}
    {mode === 'correction' && <p>The invoice stays locked. Finance must reconcile the actual Tally Day Book before any further action.</p>}
    <label style={{ display: 'grid', marginTop: 12 }}>Reason
      <textarea value={reason} maxLength={1000} onChange={e => setReason(e.target.value)} /></label>
    <label><input type="checkbox" checked={confirm} onChange={e => setConfirm(e.target.checked)} /> Confirm this action</label>
    {error && <p role="alert">{error}</p>}
  </Modal>
}

export function InvoiceAudit({ companyId, close }) {
  const [query, setQuery] = useState({})
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => {
    const controller = new AbortController()
    setResult(null); setError('')
    api.get(`/v1/companies/${companyId}/invoice-audit/`, { params: query, signal: controller.signal })
      .then(({ data }) => { if (!controller.signal.aborted) setResult(data) })
      .catch(() => { if (!controller.signal.aborted) setError('Audit history unavailable.') })
    return () => controller.abort()
  }, [companyId, query])
  return <Modal title="Invoice and Tally audit history" onClose={close}
    footer={<Button onClick={close}>Close</Button>}>
    <form onSubmit={e => { e.preventDefault(); setQuery(Object.fromEntries(new FormData(e.currentTarget))) }}>
      {['search', 'action', 'module', 'record'].map(k => <label key={k}>{k} <input name={k} /></label>)}
      <button>Search</button>
    </form>
    {error && <p role="alert">{error}</p>}
    {!result && !error && <p>Loading history…</p>}
    {result?.results.map(row => <details key={row.id}>
      <summary>{new Date(row.created_at).toLocaleString()} · {row.action} · {row.username_snapshot || row.actor_id} · #{row.target_id}</summary>
      <pre style={{ whiteSpace: 'pre-wrap' }}>{JSON.stringify(row, null, 2)}</pre>
    </details>)}
    {result && Number(query.offset || 0) > 0 && <button onClick={() => setQuery({ ...query, offset: Math.max(0, Number(query.offset) - 50) })}>Previous</button>}
    {result && Number(query.offset || 0) + 50 < result.count && <button onClick={() => setQuery({ ...query, offset: Number(query.offset || 0) + 50 })}>Next</button>}
  </Modal>
}
