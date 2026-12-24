import { useState } from 'react'
import Button from '../../components/Button'
import { LiveTallyWorkspace } from '../live-tally/LiveTally'

export default function InvoiceTallyActions({ companyId, admin }) {
  const [open, setOpen] = useState(false)
  return <>
    <Button variant="secondary" onClick={() => setOpen(true)}>Live Tally</Button>
    {open && <LiveTallyWorkspace companyId={companyId} admin={admin} modal close={() => setOpen(false)} />}
  </>
}
