import { useEffect, useState } from 'react'
import { useSelector } from 'react-redux'
import api from '../../api/axios'
import { selectActiveCompanyId } from '../../utils/companySelectors'
import Modal from '../inventory/components/Modal'
import Button from '../../components/Button'
import { SalesWorkspace } from '../invoice/TallySales'
import TallySettings from '../invoice/TallySettings'
import TallyHistory from '../invoice/TallyHistory'
import { usePageAccess } from '../../hooks/usePageAccess'
import './LiveTally.css'

const tabs = ['Company', 'Groups', 'Ledgers', 'Day Book', 'Sales vouchers', 'Purchase vouchers',
  'Ledger mapping', 'Posting history', 'Sales invoices']
function isoDay(d) {
  return [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('-')
}
function shiftDay(value, count) {
  const d = new Date(value + 'T12:00:00')
  d.setDate(d.getDate() + count)
  return isoDay(d)
}
function errorText(error) {
  return error.response?.data?.detail || (error.code === 'ECONNABORTED' ? 'Tally request timed out.' : 'Unable to read Tally. Check the connection and try again.')
}
export function LiveTallyWorkspace({ companyId, admin = false, modal = false, close }) {
  const today = isoDay(new Date())
  const [tab, setTab] = useState(modal ? 'Sales invoices' : 'Company')
  const [info, setInfo] = useState(null)
  const [connectedAt, setConnectedAt] = useState('')
  const [connectionError, setConnectionError] = useState('')
  const [connectionStatus, setConnectionStatus] = useState('Checking connection')
  const [version, setVersion] = useState(0)
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('')
  const [from, setFrom] = useState(shiftDay(today, -6))
  const [to, setTo] = useState(today)
  const [query, setQuery] = useState({ search: '', filter: '', from: shiftDay(today, -6), to: today })
  const [cursor, setCursor] = useState(null)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [detail, setDetail] = useState(null)
  const [detailError, setDetailError] = useState('')
  const [selected, setSelected] = useState(null)
  const [salesBusy, setSalesBusy] = useState(false)
  const [reportsAllowed, setReportsAllowed] = useState(true)
  const base = '/v1/companies/' + companyId + '/live-tally/'

  useEffect(() => {
    const controller = new AbortController()
    setInfo(null); setConnectionError(''); setConnectionStatus('Checking connection')
    setResult(null); setSelected(null); setReportsAllowed(true)
    api.get(base + 'company/', { signal: controller.signal, timeout: 20000 })
      .then(({ data }) => {
        if (controller.signal.aborted) return
        if (typeof data.company?.Name !== 'string' || !data.company.Name.trim()) {
          setConnectionStatus('Wrong company')
          setConnectionError('Tally did not return the configured company name. Check Tally Settings and refresh.')
          return
        }
        setInfo(data.company); setConnectedAt(data.connected_at || '')
      })
      .catch(async e => {
        if (controller.signal.aborted) return
        if (e.response?.status === 403) {
          // Invoice operators can retain their existing posting workflow without report access.
          try {
            const { data } = await api.get('/v1/companies/' + companyId + '/live-tally-sales/', {
              signal: controller.signal, timeout: 25000,
            })
            if (!controller.signal.aborted && data.ready && typeof data.company === 'string' && data.company.trim()) {
              setReportsAllowed(false); setTab('Sales invoices'); setInfo({ Name: data.company })
              setConnectionStatus('Connected')
              return
            }
          } catch { /* Keep the original access error. */ }
        }
        if (!controller.signal.aborted) {
          setConnectedAt(e.response?.data?.connected_at || '')
          setConnectionStatus(['COMPANY_MISMATCH', 'COMPANY_NOT_FOUND'].includes(e.response?.data?.category)
            ? 'Wrong company' : 'Disconnected')
          setConnectionError(errorText(e))
        }
      })
    return () => controller.abort()
  }, [base, version])

  useEffect(() => {
    if (!info || ['Company', 'Sales invoices', 'Ledger mapping', 'Posting history'].includes(tab)) return
    const controller = new AbortController()
    setLoading(true); setResult(null); setError(''); setSelected(null)
    async function load() {
      let day = cursor?.day || query.to
      let offset = cursor?.offset || 0
      if (tab !== 'Day Book') {
        const resource = tab === 'Sales vouchers' ? 'sales' : tab === 'Purchase vouchers' ? 'purchases' : tab.toLowerCase()
        const { data } = await api.get(base + resource + '/', {
          params: { search: query.search, parent: query.filter, offset, limit: 100,
            ...(['Ledgers', 'Sales vouchers', 'Purchase vouchers'].includes(tab) ? { from: query.from, to: query.to } : {}) },
          signal: controller.signal, timeout: 20000,
        })
        return { ...data, next: data.next_offset === null ? null : { offset: data.next_offset } }
      }
      // Each request covers one day. Skip empty days within the selected range.
      while (day >= query.from) {
        const { data } = await api.get(base + 'vouchers/', {
          params: { date: day, offset, limit: 100, search: query.search, type: query.filter },
          signal: controller.signal, timeout: 20000,
        })
        const previous = shiftDay(day, -1)
        const next = data.next_offset !== null ? { day, offset: data.next_offset }
          : previous >= query.from ? { day: previous, offset: 0 } : null
        if (data.results.length || !next) return { ...data, day, next }
        day = previous; offset = 0
      }
      return { results: [], next: null }
    }
    load().then(data => { if (!controller.signal.aborted) setResult(data) })
      .catch(e => { if (!controller.signal.aborted) setError(errorText(e)) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [base, info, tab, query, cursor])

  useEffect(() => {
    if (!selected) return
    const controller = new AbortController()
    setDetail(null); setDetailError('')
    const id = String(selected.id ?? '').trim()
    if (!/^[0-9]+$/.test(id) || /^0+$/.test(id)) {
      setDetailError('This voucher has an invalid Tally MasterID. Refresh the voucher list.')
      return () => controller.abort()
    }
    api.get(base + 'vouchers/' + id + '/', {
      params: { date: selected.date }, signal: controller.signal, timeout: 20000,
    }).then(({ data }) => { if (!controller.signal.aborted) setDetail(data) })
      .catch(e => { if (!controller.signal.aborted) setDetailError(errorText(e)) })
    return () => controller.abort()
  }, [base, selected])

  function changeTab(next) {
    const initialFrom = shiftDay(today, -6)
    setTab(next); setCursor(null); setSearch(''); setFilter('')
    setFrom(initialFrom); setTo(today)
    setQuery({ search: '', filter: '', from: initialFrom, to: today }); setSelected(null); setResult(null); setError('')
  }
  function apply(e) {
    e.preventDefault()
    if (['Day Book', 'Ledgers', 'Sales vouchers', 'Purchase vouchers'].includes(tab) && (!from || !to || from > to)) {
      setError('Select a valid date range.'); return
    }
    if (tab === 'Day Book' && shiftDay(to, -30) > from) {
      setError('Select a date range of up to 31 days.'); return
    }
    if (['Sales vouchers', 'Purchase vouchers'].includes(tab) && shiftDay(to, -365) > from) {
      setError('Select a date range of up to 366 days.'); return
    }
    setError(''); setCursor(null)
    setQuery({ search: search.trim(), filter: filter.trim(), from, to })
  }
  const content = <main className="live-tally">
    <header className="lt-header">
      <div><span className="lt-eyebrow">STEP 1 · CONNECTION</span>
        <h2>{info ? 'Connected' : connectionError ? connectionStatus : 'Checking connection'}</h2>
        <p>{info?.Name || 'Configured Tally company'} · Tally ERP 9</p></div>
      <button disabled={salesBusy} onClick={() => { setCursor(null); setVersion(v => v + 1) }}>Refresh connection</button>
    </header>
    {connectedAt && <p>Last successful connection · {new Date(connectedAt).toLocaleString()}</p>}
    <section className="lt-howto" aria-label="Live Tally workflow">
      {[['Connect', 'Verify the open company.'], ['Explore', 'Read company books and ledgers.'],
        ['Validate', 'Scan saved sales invoices.'], ['Post', 'Review and confirm authorized vouchers.']].map(([title, text], i) =>
        <div key={title}><b>{i + 1}</b><span><strong>{title}</strong><small>{text}</small></span></div>)}
    </section>
    {connectionError && <p className="lt-error" role="alert">{connectionError}</p>}
    {!info && !connectionError && <p role="status">Checking the open Tally company…</p>}
    {info && <>
      <div className="lt-connected">Connected to <strong>{info.Name}</strong> · Live company</div>
      <nav className="lt-tabs" aria-label="Live Tally reports">
        {tabs.filter(t => (reportsAllowed || t === 'Sales invoices') &&
          (admin || !['Ledger mapping', 'Posting history'].includes(t))).map(t =>
          <button key={t} disabled={salesBusy} aria-pressed={tab === t} onClick={() => changeTab(t)}>{t}</button>)}
      </nav>
      {!reportsAllowed && <p>Company reports require Live Tally page access.</p>}
      {tab === 'Company' ? <dl className="lt-company">
        {Object.entries(info).filter(([, value]) => value).map(([key, value]) =>
          <div key={key}><dt>{key}</dt><dd>{value}</dd></div>)}
      </dl> : tab === 'Sales invoices' ? <SalesWorkspace companyId={companyId} admin={admin}
        embedded onBusyChange={setSalesBusy} /> : tab === 'Ledger mapping' ?
        <TallySettings companyId={companyId} close={() => changeTab('Company')} saved={() => changeTab('Company')} /> :
        tab === 'Posting history' ? <TallyHistory base={'/v1/companies/' + companyId + '/'} close={() => changeTab('Company')} /> : <>
        <form className="lt-filters" onSubmit={apply}>
          <label>Search<input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search this report" /></label>
          {!['Sales vouchers', 'Purchase vouchers'].includes(tab) && <label>{tab === 'Day Book' ? 'Voucher type' : 'Parent group'}
            <input value={filter} onChange={e => setFilter(e.target.value)} placeholder="All" /></label>
          }
          {['Day Book', 'Ledgers', 'Sales vouchers', 'Purchase vouchers'].includes(tab) && <>
            <label>From<input type="date" required value={from} onChange={e => setFrom(e.target.value)} /></label>
            <label>To<input type="date" required value={to} onChange={e => setTo(e.target.value)} /></label>
          </>}
          <button type="submit">Apply filters</button>
        </form>
        {error && <p role="alert" className="lt-error">{error}</p>}
        {loading && <p role="status">Reading Tally…</p>}
        {result && !loading && <>
          {result.day && <p>Voucher date {result.day}</p>}
          {!result.results.length ? <p>No matching records.</p> : <div className="lt-table-wrap"><table>
            <thead><tr>{(tab === 'Groups' ? ['Name', 'Parent', 'Primary group']
              : tab === 'Ledgers' ? ['Name', 'Parent', 'Opening balance', 'Closing balance', 'GSTIN']
              : tab === 'Day Book' ? ['Date', 'Type', 'Number', 'Reference', 'Party', 'Amount', '']
              : ['Date', 'Number', 'Party', 'Ledger', 'Taxable', 'GST', 'Total', '']).map((h, i) => <th key={i}>{h}</th>)}</tr></thead>
            <tbody>{result.results.map((r, i) => <tr key={r.GUID || r.id || r.Name || i}>
              {(tab === 'Groups' ? [r.Name, r.Parent, r.PrimaryGroup]
                : tab === 'Ledgers' ? [r.Name, r.Parent, r.OpeningBalance, r.ClosingBalance, r.GSTIN]
                : tab === 'Day Book' ? [r.date, r.type, r.number, r.reference, r.party, r.amount]
                : [r.date, r.number, r.party, r.ledger, r.taxable, r.gst, r.total]).map((v, n) => <td key={n}>{v ?? '—'}</td>)}
              {['Day Book', 'Sales vouchers', 'Purchase vouchers'].includes(tab) &&
                <td><button disabled={!r.id} onClick={() => setSelected(r)}>Details</button></td>}
            </tr>)}</tbody>
          </table></div>}
          <div className="lt-actions">
            {cursor && <button onClick={() => setCursor(null)}>Back to first page</button>}
            {result.next && <button onClick={() => setCursor(result.next)}>Next page / date</button>}
          </div>
        </>}
        {selected && <section className="lt-detail">
          <div className="lt-header"><h2>Voucher {selected.number}</h2><button onClick={() => setSelected(null)}>Close details</button></div>
          {detailError ? <p role="alert" className="lt-error">{detailError}</p> : !detail ? <p>Loading details…</p> : <>
            <p>{detail.date} · {detail.type} · {detail.party}</p>
            {detail.narration && <p>{detail.narration}</p>}
            <div className="lt-table-wrap"><table><thead><tr><th>Ledger</th><th>Amount (Tally signed)</th><th>Entry</th></tr></thead>
              <tbody>{detail.entries.map((entry, i) => <tr key={i}><td>{entry.ledger || '—'}</td><td>{entry.amount || '—'}</td>
                <td>{entry.deemed_positive?.toLowerCase() === 'yes' ? 'Debit' : entry.deemed_positive?.toLowerCase() === 'no' ? 'Credit' : '—'}</td></tr>)}</tbody>
            </table></div>
            {!detail.entries.length && <p>No ledger entries returned by Tally.</p>}
          </>}
        </section>}
      </>}
    </>}
  </main>
  if (modal) return <Modal title="Live Tally · Company workspace" subheader={info?.Name || 'Configured Tally company'}
    size="workspace" onClose={() => !salesBusy && close()}
    footer={<Button variant="secondary" disabled={salesBusy} onClick={close}>Close</Button>}>{content}</Modal>
  return content
}
export default function LiveTally() {
  const companyId = useSelector(selectActiveCompanyId)
  const { isSuperuser } = usePageAccess()
  return <LiveTallyWorkspace key={companyId} companyId={companyId} admin={isSuperuser} />
}
