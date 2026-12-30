import TallySales from './TallySales'

export default function InvoiceTallyActions({ companyId, admin }) {
  return <TallySales key={'sales-' + companyId} companyId={companyId} admin={admin} />
}
