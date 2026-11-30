import { useEffect, useState } from 'react'
import api from '../../api/axios'
import Alert from '../../components/Alert'
import Modal from '../inventory/components/Modal'
import { getErrorMessage } from '../../utils/errors'

function SavedFields({ value }) {
  if (Array.isArray(value)) {
    return <ol>{value.map((item, index) => <li key={index}><SavedFields value={item} /></li>)}</ol>
  }
  if (value && typeof value === 'object') {
    return (
      <dl>
        {Object.entries(value).map(([key, field]) => (
          <div key={key}>
            <dt><strong>{key.replaceAll('_', ' ')}</strong></dt>
            <dd><SavedFields value={field} /></dd>
          </div>
        ))}
      </dl>
    )
  }
  return <>{value === null || value === '' ? '—' : String(value)}</>
}

export default function SavedRecordDocument({ isOpen, onClose, order, docType, subType, title }) {
  const [result, setResult] = useState(null)
  const companyId = order?.company_id
  const orderId = order?.sales_order_id || order?.order_id || order?.id
  const key = JSON.stringify([companyId, orderId, docType, subType])

  useEffect(() => {
    if (!isOpen || !companyId || !orderId || !docType) return
    const controller = new AbortController()
    api.get(`/v1/companies/${companyId}/orders/${encodeURIComponent(orderId)}/documents/${docType}/`, {
      params: { sub_type: subType },
      signal: controller.signal,
    }).then(({ data }) => {
      if (!controller.signal.aborted) setResult({ key, document: data })
    }).catch((error) => {
      if (!controller.signal.aborted) setResult({ key, error: getErrorMessage(error) })
    })
    return () => controller.abort()
  }, [companyId, docType, isOpen, key, orderId, subType])

  const current = result?.key === key ? result : null
  const document = current?.document
  return (
    <Modal isOpen={isOpen} onClose={onClose} title={title} subheader={order?.order_number} size="lg">
      {!companyId || !orderId ? <Alert type="error">This record has no linked company or order.</Alert>
        : !current ? <p role="status">Loading saved document…</p>
          : current.error ? <Alert type="error">{current.error}</Alert>
            : !document?.found ? <p>No saved document is available for this order.</p>
              : <>
                  {document.file_url && <a href={document.file_url} target="_blank" rel="noopener noreferrer">Open saved attachment</a>}
                  <SavedFields value={document.data} />
                </>}
    </Modal>
  )
}
