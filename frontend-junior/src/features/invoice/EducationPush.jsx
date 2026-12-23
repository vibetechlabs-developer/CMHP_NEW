import { useRef, useState } from 'react'
import Button from '../../components/Button'
import { formatINR } from '../../utils/formatters'

function userFacingError(message, row) {
  const dateBlocked = /Use a dummy bill dated the 1st or 2nd in FY 2026[–-]27/i.test(message)
  if (!dateBlocked) return message
  const [year, month, day] = String(row.date || '').split('-').map(Number)
  const date = year && month && day
    ? new Date(Date.UTC(year, month - 1, day)).toLocaleDateString('en-IN', {
      day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC',
    })
    : row.date
  return `This test company accepts dummy vouchers dated only the 1st or 2nd of a month in FY 2026–27. This bill is dated ${date}, so it stays as a draft. For testing, use a dummy bill dated the 1st or 2nd; keep real invoice dates unchanged.`
}

export function PushReview({ row, request, Ledgers, done, setBusy, busy }) {
  const [preview, setPreview] = useState(null)
  const [error, setError] = useState('')
  const [confirmed, setConfirmed] = useState(false)
  const running = useRef(false)
  const source = row.bank ? { bank: row.bank } : { bill: row.draft }
  async function act(action) {
    if (running.current || busy) return
    running.current = true
    setBusy(true)
    setError('')
    try {
      if (action === 'preview') {
        const data = await request(action, source)
        const bill = data.bill
        if (!data.token || bill?.company !== 'CMHP PHARMA TEST' || bill.reference !== row.reference ||
            bill.kind !== row.kind || bill.date !== row.date || bill.party !== row.party ||
            Number(bill.total) !== Number(row.total) || bill.entries.length !== row.entries.length ||
            !row.entries.every(x => bill.entries.some(y => y.role === x.role && Number(y.amount) === Number(x.amount)))) {
          throw new Error('The server preview differs from this voucher. Check the amounts and reference.')
        }
        setPreview(data)
      } else {
        const data = await request(action, action === 'verify' ? source : {
          ...(row.bank ? source : { id: preview.id, version: preview.version }), token: preview.token, confirmed: true,
        })
        if (data.status !== 'Posted' || typeof data.voucher !== 'string' || !data.voucher.trim())
          throw new Error('No verified voucher number returned.')
        done({ voucher: data.voucher, entries: preview?.bill.entries || row.entries })
      }
    } catch (err) {
      const message = userFacingError(err.message, row)
      if (action === 'post') done({ uncertain: true, failure: message })
      else setError(message)
    } finally {
      running.current = false
      setBusy(false)
    }
  }
  if (row.voucher) return <p role="status">Verified in CMHP PHARMA TEST · Voucher {row.voucher}</p>
  return <div className="td-push">
    {row.uncertain ? <>
      <p role="alert">{row.failure} Check the Tally Day Book and sync history. Do not resend.</p>
      {row.bank && <Button disabled={busy} onClick={() => act('verify')}>Verify existing bank voucher</Button>}
    </> : preview ? <>
      <strong>Final Tally preview · {preview.bill.company} · {row.reference} · {row.date}</strong>
      <Ledgers rows={[preview.bill]} />
      <label className="td-check"><input type="checkbox" checked={confirmed} disabled={busy}
        onChange={e => setConfirmed(e.target.checked)} />I checked the party, ledgers, date and total. I authorize one voucher in CMHP PHARMA TEST.</label>
      <div className="td-nav"><Button variant="secondary" disabled={busy} onClick={() => { setConfirmed(false); setPreview(null) }}>Cancel</Button>
        <Button disabled={!confirmed || busy} onClick={() => act('post')}>Confirm &amp; post {formatINR(row.total)}</Button></div>
    </> : <>
      <span className="td-eyebrow">STEP 4 · PREVIEW IN TALLY</span>
      <small>Preview checks the destination and ledger entries without posting. This demo creates an accounting voucher with party, sales/purchase and GST totals; it does not create stock-item lines. Tally Educational accepts only vouchers dated on the 1st or 2nd.</small>
      <Button disabled={busy} onClick={() => act('preview')}>Push to Tally</Button>
    </>}
    {error && <p role="alert">{error}</p>}
    {busy && <small>Checking Tally…</small>}
  </div>
}
