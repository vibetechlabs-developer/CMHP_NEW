import TallySales from './TallySales'
import TallyDemo from './TallyDemo'

export default function InvoiceTallyActions({ companyId, admin }) {
  return <>
    <TallySales key={'sales-' + companyId} companyId={companyId} admin={admin} />
    <TallyDemo key={'demo-' + companyId} companyId={companyId} admin={admin} />
  </>
}
