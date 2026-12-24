import { useEffect, useState } from 'react'
import { useSelector } from 'react-redux'
import api from '../../api/axios'
import { selectActiveCompanyId } from '../../utils/companySelectors'
import './LiveTally.css'

const tabs = ['Company', 'Groups', 'Ledgers', 'Vouchers']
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
function Report({ companyId }) {
  const today = isoDay(new Date())
  const [tab, setTab] = useState('Company')
  const [info, setInfo] = useState(null)
  const [connectionError, setConnectionError] = useState('')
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
  const base = '/v1/companies/' + companyId + '/live-tally/'

  useEffect(() => {
    const controller = new AbortController()
    setInfo(null); setConnectionError(''); setResult(null); setSelected(null)
    api.get(base + 'company/', { signal: controller.signal, timeout: 20000 })
      .then(({ data }) => { if (!controller.signal.aborted) setInfo(data.company) })
      .catch(e => { if (!controller.signal.aborted) setConnectionError(errorText(e)) })
    return () => controller.abort()
  }, [base, version])

  useEffect(() => {
    if (!info || tab === 'Company') return
    const controller = new AbortController()
    setLoading(true); setResult(null); setError(''); setSelected(null)
    async function load() {
      let day = cursor?.day || query.to
      let offset = cursor?.offset || 0
      if (tab !== 'Vouchers') {
        const { data } = await api.get(base + tab.toLowerCase() + '/', {
          params: { search: query.search, parent: query.filter, offset, limit: 100,
            ...(tab === 'Ledgers' ? { from: query.from, to: query.to } : {}) },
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
    if ((tab === 'Vouchers' || tab === 'Ledgers') && (!from || !to || from > to)) {
      setError('Select a valid date range.'); return
    }
    if (tab === 'Vouchers' && shiftDay(to, -30) > from) {
      setError('Select a date range of up to 31 days.'); return
    }
    setError(''); setCursor(null)
    setQuery({ search: search.trim(), filter: filter.trim(), from, to })
  }
  return <main className="live-tally">
    <header className="lt-header">
      <div><h1>Live Tally</h1><p>Production read-only company reporting from Tally ERP 9</p></div>
      <button onClick={() => { setCursor(null); setVersion(v => v + 1) }}>Refresh connection</button>
    </header>
    {connectionError && <p className="lt-error" role="alert">{connectionError}</p>}
    {!info && !connectionError && <p role="status">Checking the open Tally company…</p>}
    {info && <>
      <div className="lt-connected">Connected to <strong>{info.Name}</strong> · Read only</div>
      <nav className="lt-tabs" aria-label="Live Tally reports">
        {tabs.map(t => <button key={t} aria-pressed={tab === t} onClick={() => changeTab(t)}>{t}</button>)}
      </nav>
      {tab === 'Company' ? <dl className="lt-company">
        {Object.entries(info).filter(([, value]) => value).map(([key, value]) =>
          <div key={key}><dt>{key}</dt><dd>{value}</dd></div>)}
      </dl> : <>
        <form className="lt-filters" onSubmit={apply}>
          <label>Search<input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search this report" /></label>
          <label>{tab === 'Vouchers' ? 'Voucher type' : 'Parent group'}
            <input value={filter} onChange={e => setFilter(e.target.value)} placeholder="All" /></label>
          {(tab === 'Vouchers' || tab === 'Ledgers') && <>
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
              : ['Date', 'Type', 'Number', 'Reference', 'Party', 'Amount', '']).map((h, i) => <th key={i}>{h}</th>)}</tr></thead>
            <tbody>{result.results.map((r, i) => <tr key={r.GUID || r.id || r.Name || i}>
              {(tab === 'Groups' ? [r.Name, r.Parent, r.PrimaryGroup]
                : tab === 'Ledgers' ? [r.Name, r.Parent, r.OpeningBalance, r.ClosingBalance, r.GSTIN]
                : [r.date, r.type, r.number, r.reference, r.party, r.amount]).map((v, n) => <td key={n}>{v || '—'}</td>)}
              {tab === 'Vouchers' && <td><button disabled={!r.id} onClick={() => setSelected(r)}>Details</button></td>}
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
}
export default function LiveTally() {
  const companyId = useSelector(selectActiveCompanyId)
  return <Report key={companyId} companyId={companyId} />
}
