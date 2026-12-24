import { useState } from 'react'
import Button from '../../components/Button'
import { formatINR } from '../../utils/formatters'
import Modal from '../inventory/components/Modal'
import vouchers from './tallyDemoVouchers.json'
import drafts from './tallyDemoDrafts.json'
import { Entry, BankImport } from './EducationEntry'
import { identity, day, bankEntry } from './educationBooks'
import { educationRequest } from './educationApi'
import { PushReview } from './EducationPush'
import TallySettings from './TallySettings'
import TallyHistory from './TallyHistory'
import './TallyDemo.css'

const examples = {
  Purchase: [['P18', 'Local purchase · 18% GST']],
  Sales: [
    ['S18', 'Local sale · 18% GST'], ['IG', 'Interstate sale · 18% IGST'],
    ['MIX', 'Mixed rates · 5% and 12%'],
    ['ROUND', 'Round-off · −₹0.18'],
  ],
  Bank: [['RECEIPT', 'Receipt · Customer payment'], ['PAYMENT', 'Payment · Supplier payment'],
    ['CONTRA', 'Contra · Cash withdrawal']],
}

function bank(kind, party, amount) {
  return bankEntry({ kind, party, amount: String(amount), reference: 'DEMO-' + kind.toUpperCase(),
    date: day, description: 'Educational sample' }, 'QA Bank')
}

const samples = [
  ...vouchers.map(row => ({ ...row, draft: drafts.find(d => d.number === row.reference) })),
  bank('Receipt', 'QA Buyer', 1180),
  bank('Payment', 'QA Supplier', -1180),
  bank('Contra', 'QA Cash', -500),
]
const paise = amount => Math.round(Number(amount) * 100)
const money = amount => formatINR(amount / 100)

function Ledgers({ rows }) {
  const balances = new Map()
  for (const row of rows) {
    for (const { ledger, amount } of row.entries) {
      balances.set(ledger, (balances.get(ledger) || 0) + paise(amount))
    }
  }
  const debit = [...balances.values()].reduce((sum, n) => sum + Math.max(0, -n), 0)
  const credit = [...balances.values()].reduce((sum, n) => sum + Math.max(0, n), 0)
  return <div className="td-scroll">
    <table aria-label="Ledger entries">
      <thead><tr><th>Ledger</th><th>Debit</th><th>Credit</th></tr></thead>
      <tbody>{[...balances].map(([ledger, n]) => <tr key={ledger}>
        <td>{ledger}</td><td>{n < 0 ? money(-n) : '—'}</td><td>{n > 0 ? money(n) : '—'}</td>
      </tr>)}</tbody>
      <tfoot><tr><th>Total</th><th>{money(debit)}</th><th>{money(credit)}</th></tr></tfoot>
    </table>
  </div>
}

function DemoPanel({ close, companyId, admin }) {
  const [editor, setEditor] = useState(false)
  const [busy, setBusy] = useState(false)
  const [panel, setPanel] = useState('')
  const [connection, setConnection] = useState(null)
  const [message, setMessage] = useState('')
  const [view, setView] = useState('Purchase')
  const [code, setCode] = useState('P18')
  const [book, setBook] = useState([])
  const [confirmReset, setConfirmReset] = useState(false)
  const bill = samples.find(item => item.reference.endsWith('-' + code))
  const added = book.some(row => identity(row) === identity(bill))
  const options = examples[view]
  const request = (action, values) => educationRequest(companyId, action, values)

  function add(rows) {
    setBook(prev => {
      const unique = new Map(prev.map(r => [identity(r), r]))
      for (const row of rows) if (!unique.has(identity(row))) unique.set(identity(row), row)
      return [...unique.values()]
    })
    selectView('Day Book')
  }

  async function connect() {
    setBusy(true)
    setMessage('Checking the test company…')
    setConnection(null)
    try {
      const result = await request('connect')
      if (result.company !== 'CMHP PHARMA TEST') throw new Error('Wrong company. Connection blocked.')
      setConnection(result)
      setMessage('Connected to CMHP PHARMA TEST · ' + result.ledgers.length + ' ledgers')
    } catch (err) { setMessage(err.message) }
    finally { setBusy(false) }
  }

  function selectView(name) {
    setEditor(false)
    setView(name)
    setConfirmReset(false)
    if (examples[name]) setCode(examples[name][0][0])
  }

  if (panel === 'settings') return <TallySettings education companyId={companyId} close={() => setPanel('')}
    saved={() => { setPanel(''); setConnection(null); setMessage('Settings saved. Check connection before posting.') }} />
  if (panel === 'history') return <TallyHistory base={`/v1/companies/${companyId}/`} close={() => setPanel('')} />
  const connectionLabel = connection ? `Connected · ${connection.company}` : 'Not connected'
  const statusText = message || 'Open CMHP PHARMA TEST in Tally, then check the connection.'
  return <Modal title="Tally · Accounting vouchers" size="xl" className="tally-demo"
    subheader="CMHP PHARMA TEST · Tally.ERP 9 Educational" onClose={() => !busy && close()}
    footer={<>
      <Button variant="secondary" disabled={busy} onClick={close}>Close demo</Button>
      {options && !editor && <Button disabled={added || busy}
        onClick={() => setBook(prev => prev.includes(bill) ? prev : [...prev, bill])}>
        {added ? 'Added to Day Book' : 'Add to demo Day Book'}
      </Button>}
    </>}>
    <div className="td-note"><span className="td-note-icon" aria-hidden="true">!</span><div>
      <strong>Test company only</strong><span>Use dummy bills and vouchers in CMHP PHARMA TEST. Uploads are processed on the ERP server.</span>
      <small>QA Purchase and QA Input IGST are sample ledgers. In a live company, map these roles to that company’s own Purchase and Input GST ledgers in Ledger Settings.</small>
      <small>Closing clears this temporary Day Book. Saved drafts, sync history and confirmed test vouchers remain.</small>
    </div></div>
    <section className={`td-connection ${connection ? 'is-connected' : message && !busy ? 'has-message' : ''}`} aria-label="Tally connection">
      <div className="td-connection-copy">
        <span className="td-eyebrow">STEP 1 · CONNECTION</span>
        <strong>{connectionLabel}</strong>
        <small role="status">{busy ? 'Checking Tally connection…' : statusText}</small>
      </div>
      <div className="td-connection-actions">
        <Button disabled={busy} onClick={connect}>{busy ? 'Checking…' : connection ? 'Check again' : 'Check test company'}</Button>
        {admin && <>
          <Button variant="secondary" disabled={busy} onClick={() => setPanel('settings')}>Ledger settings</Button>
          <Button variant="secondary" disabled={busy} onClick={() => setPanel('history')}>Sync history</Button>
        </>}
      </div>
    </section>
    <section className="td-howto" aria-label="How to use Tally demo">
      <div className="td-howto-title"><strong>How it works</strong><small>Posting happens only after you review and confirm.</small></div>
      <ol>
        <li><span>1</span><div><b>Connect</b><small>Open the test company in Tally.</small></div></li>
        <li><span>2</span><div><b>Prepare</b><small>Supplier bill received = Purchase; bill issued by CMHP = Sales.</small></div></li>
        <li><span>3</span><div><b>Review</b><small>Add it to this temporary Day Book.</small></div></li>
        <li><span>4</span><div><b>Post &amp; verify</b><small>Preview, confirm, then check the voucher.</small></div></li>
      </ol>
    </section>
    <datalist id="td-ledgers">{connection?.ledgers.map(l => <option key={l.name} value={l.name}>{l.group}</option>)}</datalist>
    <div className="td-section-heading"><div><span className="td-eyebrow">STEP 2 · PREPARE</span><strong>Choose what you want to work with</strong></div>
      <small>Samples are for practice in the test company.</small></div>
    <div className="td-nav td-tabs" role="group" aria-label="Accounting views">
      {[...Object.keys(examples), 'Day Book', 'Ledger balances'].map(name =>
        <Button key={name} disabled={busy} aria-pressed={view === name} variant={view === name ? 'primary' : 'secondary'}
          onClick={() => selectView(name)}>{name}{name === 'Day Book' && ' (' + book.length + ')'}</Button>)}
    </div>
    {options && <div className="td-nav td-entry-actions">
      <Button disabled={busy} variant={editor ? 'secondary' : 'primary'} onClick={() => setEditor(!editor)}>
        {editor ? 'Back to samples' : view === 'Bank' ? 'Import statement / Manual bank entry' : 'Manual entry / Scan bill'}
      </Button>
      <small>{view === 'Bank' ? 'Use a sample or import a dummy bank statement.' : 'Use a sample voucher or enter / scan a dummy bill.'}</small>
    </div>}
    {editor ? (view === 'Bank' ? <BankImport request={request} add={add} book={book} /> :
      <Entry kind={view} request={request} add={add} book={book} Ledgers={Ledgers} mapping={connection?.mapping}
        onKindDetected={detected => { setView(detected); setCode(examples[detected][0][0]) }} />)
    : options ? <>
      <div className="td-head">
        <div><span className="td-eyebrow">SAMPLE PREVIEW</span><strong>{bill.kind} · As Voucher</strong><small>Reference {bill.reference} · Party {bill.party}</small></div>
        <label>Sample voucher
          <select value={code} onChange={e => setCode(e.target.value)}>
            {options.map(([id, label]) => <option key={id} value={id}>{label}</option>)}
          </select>
        </label>
      </div>
      <div className="td-summary">
        {view === 'Bank' ? <span>Sample bank entry · No statement imported</span> : <>
          <span>Taxable {formatINR(bill.taxable)}</span>
          <span>GST {money(paise(bill.cgst) + paise(bill.sgst) + paise(bill.igst))}</span>
          {Number(bill.rounding) !== 0 && <span>Round-off {formatINR(bill.rounding)}</span>}
        </>}
        <strong>Net {formatINR(bill.total)}</strong>
      </div>
      <Ledgers rows={[bill]} />
      {added && <p className="td-inline-success" role="status">Added to the temporary Day Book. Open Day Book to review it before posting.</p>}
      {!added && <p className="td-stage-hint">Ready to practise? <b>Add to demo Day Book</b> places this sample in the temporary list. It does not create a Tally voucher.</p>}
    </> : !book.length ? <p>Add a sample voucher to see the Day Book and ledger balances.</p> :
      view === 'Day Book' ? <>
        <div className="td-head"><div><span className="td-eyebrow">STEP 3 · REVIEW</span><strong>Day Book · Review before posting</strong>
          <small>{book.length} {book.length === 1 ? 'voucher' : 'vouchers'} staged in this temporary session. Select a row to preview or verify it.</small></div>
          {confirmReset ? <div className="td-nav">
            <Button variant="secondary" onClick={() => setConfirmReset(false)}>Cancel</Button>
            <Button disabled={busy} onClick={() => { setBook([]); selectView('Purchase') }}>Confirm reset</Button>
          </div> : <Button disabled={busy} variant="secondary" onClick={() => setConfirmReset(true)}>Reset demo</Button>}
        </div>
        {book.map(row => <details key={identity(row)}>
          <summary>{row.date} · {row.kind} · {row.party} · {row.reference} · {formatINR(row.total)} · {row.voucher ? 'Verified' : row.uncertain ? 'Check Tally' : 'Local'}</summary>
          <Ledgers rows={[row]} />
          <PushReview row={row} request={request} Ledgers={Ledgers} busy={busy} setBusy={setBusy}
            done={result => setBook(prev => prev.map(item => item === row ? { ...item, ...result } : item))} />
        </details>)}
      </> : <><div className="td-head"><div><span className="td-eyebrow">LEDGER VIEW</span><strong>Closing balances</strong><small>Calculated from vouchers in this temporary Day Book · opening balances are zero.</small></div></div><Ledgers rows={book} /></>}
  </Modal>
}

export default function TallyDemo({ companyId, admin }) {
  const [open, setOpen] = useState(false)
  return <>
    <Button variant="secondary" onClick={() => setOpen(true)}>Tally Educational Demo</Button>
    {open && <DemoPanel companyId={companyId} admin={admin} close={() => setOpen(false)} />}
  </>
}
