import { useCallback, useEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router-dom'
import Button from '../../../components/Button'
import Alert from '../../../components/Alert'
import StatusPill from '../../../components/StatusPill'
import Modal from '../components/Modal'
import { getErrorMessage } from '../../../utils/errors'
import useSelectedCompany from '../../../hooks/useSelectedCompany'
import { usePageAccess } from '../../../hooks/usePageAccess'
import { controlSamplesService } from '../controlSamplesService'
import './CommonInventory.css'
import './ControlSampleRegisterTab.css'

const SAMPLE_FIELDS = [
  { name: 'batchNo', label: 'Batch number', required: true, maxLength: 100 },
  { name: 'productName', label: 'Product name', required: true, maxLength: 255 },
  { name: 'productCode', label: 'Product code', maxLength: 32 },
  { name: 'packSize', label: 'Pack size', placeholder: 'e.g. 30 mL', maxLength: 100 },
  { name: 'sampleQty', label: 'Retained quantity', type: 'number', min: '0.001', step: '0.001', required: true },
  { name: 'unit', label: 'Unit', placeholder: 'e.g. Bottles, strips', required: true, maxLength: 40 },
  { name: 'mfgDate', label: 'Manufacturing date', type: 'date' },
  { name: 'expDate', label: 'Product expiry date', type: 'date' },
  { name: 'storageLocation', label: 'Storage location', placeholder: 'e.g. Control room, rack A, shelf 2', required: true, maxLength: 255 },
  { name: 'arNo', label: 'AR number', maxLength: 100 },
  { name: 'testedBy', label: 'Tested by', maxLength: 255 },
]

const STATUSES = {
  ACTIVE: { label: 'In storage', tone: 'success' },
  DUE_DISPOSAL: { label: 'Expired', tone: 'warning' },
  DISPOSED: { label: 'Discarded', tone: 'neutral' },
}

function SampleStatus({ status }) {
  return <StatusPill tone={STATUSES[status]?.tone}>{STATUSES[status]?.label || status}</StatusPill>
}

export default function ControlSampleRegisterTab() {
  const { state: handoff } = useLocation()
  const { canEdit } = usePageAccess()
  const canEditSamples = canEdit('control_samples')
  const { companies, companiesReady, companiesError, companyId, realCompanyId, setCompanyId } = useSelectedCompany()
  const activeCompanyId = companyId || realCompanyId
  const handoffApplied = useRef(false)
  const requestId = useRef(0)
  const [result, setResult] = useState({ results: [], count: 0, hasNext: false })
  const [page, setPage] = useState(1)
  const [pending, setPending] = useState(true)
  const samples = result.results
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [search, setSearch] = useState(handoff?.batchNo || '')
  const [statusFilter, setStatusFilter] = useState('ALL')
  const [logOpen, setLogOpen] = useState(false)
  const [selectedBatch, setSelectedBatch] = useState(null)
  const [disposalTarget, setDisposalTarget] = useState(null)
  const [details, setDetails] = useState(null)
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)
  const [remarks, setRemarks] = useState('')
  const [editingSample, setEditingSample] = useState(null)
  const quantityInput = useRef(null)

  useEffect(() => {
    if (logOpen && selectedBatch) quantityInput.current?.focus()
  }, [logOpen, selectedBatch])

  useEffect(() => {
    if (!companiesReady || !handoff?.companyId || handoffApplied.current) return
    if (companies.some((company) => String(company.id) === String(handoff.companyId))) {
      if (String(activeCompanyId) !== String(handoff.companyId)) setCompanyId(Number(handoff.companyId))
    }
  }, [activeCompanyId, companies, companiesReady, handoff, setCompanyId])

  const fetchSamples = useCallback(async () => {
    const request = ++requestId.current
    setError('')
    if (!companiesReady || !activeCompanyId) {
      setResult({ results: [], count: 0, hasNext: false })
      setLoading(!companiesReady && !companiesError)
      return
    }
    setLoading(true)
    try {
      const filters = { companyId: activeCompanyId, search: search.trim(), page }
      const data = pending
        ? await controlSamplesService.listPendingBatches(filters)
        : await controlSamplesService.listSamplePage({ ...filters, status: statusFilter, sampleType: 'RETENTION' })
      if (request === requestId.current) setResult(data)
    } catch (err) {
      if (request === requestId.current) setError(getErrorMessage(err))
    } finally {
      if (request === requestId.current) setLoading(false)
    }
  }, [activeCompanyId, companiesReady, companiesError, page, search, statusFilter, pending])

  useEffect(() => {
    fetchSamples()
    return () => { requestId.current += 1 }
  }, [fetchSamples])

  useEffect(() => {
    if (!pending || loading || error || handoffApplied.current || !handoff?.batchNo ||
        String(handoff.companyId) !== String(activeCompanyId)) return
    handoffApplied.current = true
    const batch = samples.find((sample) => sample.batchNo === handoff.batchNo)
    if (batch) {
      setSelectedBatch(batch)
      setLogOpen(true)
    } else {
      setNotice('This batch is not awaiting a sample. Check Recorded Samples or confirm that production is complete.')
    }
  }, [activeCompanyId, error, handoff, loading, pending, samples])

  const clearFilters = () => {
    setPage(1)
    setSearch('')
    setStatusFilter('ALL')
  }
  const filtered = Boolean(search.trim() || statusFilter !== 'ALL')
  const openLog = (batch = null) => {
    setFormError('')
    setSelectedBatch(batch)
    setLogOpen(true)
  }
  const changeView = (showPending) => {
    setLogOpen(false)
    clearFilters()
    setPending(showPending)
  }
  const openDisposal = (sample) => {
    setFormError('')
    setRemarks('')
    setDisposalTarget(sample)
  }

  const saveSample = async (event) => {
    event.preventDefault()
    if (saving || !activeCompanyId) return
    const fields = Object.fromEntries(new FormData(event.currentTarget))
    if (!fields.expDate) {
      setFormError('Enter the product expiry date.')
      return
    }
    if (fields.mfgDate && fields.expDate && fields.expDate < fields.mfgDate) {
      setFormError('Product expiry date must be on or after the manufacturing date.')
      return
    }

    setSaving(true)
    setFormError('')
    try {
      await controlSamplesService.logSample({ ...fields, companyId: activeCompanyId, sampleType: 'RETENTION', batchPlanId: selectedBatch?.id })
      setLogOpen(false)
      setNotice(`Retention sample recorded for batch ${fields.batchNo}.`)
      if (selectedBatch) {
        setPage(1)
        setSearch(fields.batchNo)
        setStatusFilter('ALL')
        setPending(false)
      } else if (filtered || page !== 1) clearFilters()
      else await fetchSamples()
    } catch (err) {
      setFormError(getErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const recordDisposal = async (event) => {
    event.preventDefault()
    if (saving || !activeCompanyId || disposalTarget?.status !== 'DUE_DISPOSAL' || !remarks.trim()) return
    setSaving(true)
    setFormError('')
    try {
      await controlSamplesService.disposeSample(disposalTarget.id, { companyId: activeCompanyId, remarks: remarks.trim() })
      setNotice(`Retention sample discarded for batch ${disposalTarget.batchNo}.`)
      setDisposalTarget(null)
      if (page > 1 && statusFilter !== 'ALL' && samples.length === 1) setPage(page - 1)
      else await fetchSamples()
    } catch (err) {
      setFormError(getErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const saveSampleChanges = async (event) => {
    event.preventDefault()
    if (saving || !activeCompanyId) return
    setSaving(true)
    setFormError('')
    try {
      const fields = Object.fromEntries(new FormData(event.currentTarget))
      await controlSamplesService.updateSample(editingSample.id, { ...fields, companyId: activeCompanyId })
      setNotice(`Sample updated for batch ${editingSample.batchNo}.`)
      setEditingSample(null)
      await fetchSamples()
    } catch (err) {
      setFormError(getErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const renderField = ({ name, label, required, ...attributes }, defaults = {}) => (
    <label key={name}>{label}{required && ' *'}
      <input className="ci-input" name={name} required={required} defaultValue={defaults[name]} {...attributes} />
    </label>
  )

  return (
    <div className="ci-container control-samples">
      <div className="ci-header">
        <div className="ci-header-titles">
          <h1>Control Samples</h1>
          <p>Record retention samples from completed batches. Discard them after their product expiry date.</p>
        </div>
        <div className="control-samples-actions">
          <Button size="sm" variant="secondary" onClick={fetchSamples} disabled={loading || !activeCompanyId}>Refresh</Button>
          {canEditSamples && !pending && <Button size="sm" variant="secondary" onClick={() => openLog()} disabled={!companiesReady || !activeCompanyId}>Log unlinked sample</Button>}
        </div>
      </div>

      {notice && <Alert type="success" onClose={() => setNotice('')}>{notice}</Alert>}
      {companiesError && <Alert type="error">{companiesError}</Alert>}

      <div className="control-samples-tabs" aria-label="Sample register views">
        <Button disabled={saving} aria-pressed={pending} variant={pending ? 'primary' : 'secondary'} onClick={() => changeView(true)}>Batches to record</Button>
        <Button disabled={saving} aria-pressed={!pending} variant={!pending ? 'primary' : 'secondary'} onClick={() => changeView(false)}>Saved samples</Button>
      </div>

      <div className="control-samples-filters">
        <label>Company
          <select className="ci-select" disabled={saving} value={activeCompanyId || ''} onChange={(event) => {
            setLogOpen(false)
            setNotice('')
            setEditingSample(null)
            setDisposalTarget(null)
            setDetails(null)
            setPage(1)
            setCompanyId(Number(event.target.value))
          }}>
            {!activeCompanyId && <option value="">Select company</option>}
            {companies.map((company) => <option key={company.id} value={company.id}>{company.legal_name || company.name || company.code}</option>)}
          </select>
        </label>
        <label>Search samples
          <input className="ci-input" type="search" placeholder={pending ? 'Batch, product or sales order' : 'Batch, product, AR number or storage location'} value={search} onChange={(event) => {
            setSearch(event.target.value)
            setPage(1)
          }} />
        </label>
        {!pending && <label>Status
          <select className="ci-select" value={statusFilter} onChange={(event) => {
            setStatusFilter(event.target.value)
            setPage(1)
          }}>
            <option value="ALL">All statuses</option>
            {Object.entries(STATUSES).map(([key, status]) => <option key={key} value={key}>{status.label}</option>)}
          </select>
        </label>}
        {filtered && <Button size="sm" variant="secondary" onClick={clearFilters}>Clear filters</Button>}
      </div>

      {logOpen && selectedBatch && (
        <section className="control-sample-entry" aria-labelledby="sample-entry-title">
          <h2 id="sample-entry-title">Record sample for {selectedBatch.batchNo}</h2>
          <p>{[selectedBatch.productName, selectedBatch.productCode, selectedBatch.packSize].filter(Boolean).join(' · ')}</p>
          <form key={selectedBatch.id} className="control-samples-form" onSubmit={saveSample}>
            {formError && <Alert type="error">{formError}</Alert>}
            <input type="hidden" name="batchNo" value={selectedBatch.batchNo} />
            <input type="hidden" name="productName" value={selectedBatch.productName} />
            <div className="control-samples-field-grid">
              {SAMPLE_FIELDS.filter(({ name }) => ['sampleQty', 'unit', 'storageLocation', 'expDate'].includes(name)).map((field) =>
                renderField(
                  {
                    ...field,
                    required: true,
                    ref: field.name === 'sampleQty' ? quantityInput : undefined,
                  },
                  selectedBatch.batchNo === handoff?.batchNo ? { sampleQty: handoff.sampleQty, unit: handoff.unit } : {},
                )
              )}
            </div>
            <details>
              <summary>Optional batch details and notes</summary>
              <div className="control-samples-field-grid">
                {SAMPLE_FIELDS.filter(({ name }) => ['mfgDate', 'arNo', 'testedBy'].includes(name)).map((field) => renderField(field))}
                <label>Notes<textarea className="ci-input" name="notes" rows={2} maxLength={2000} /></label>
              </div>
            </details>
            <div className="control-samples-actions">
              <Button variant="secondary" disabled={saving} onClick={() => setLogOpen(false)}>Cancel</Button>
              <Button type="submit" loading={saving}>Save sample</Button>
            </div>
          </form>
        </section>
      )}

      {error ? <Alert type="error">{error}</Alert> : (
        <div className="ci-table-wrap">
          {loading ? <p className="control-samples-empty" role="status">Loading control samples…</p> : !samples.length ? (
            <div className="control-samples-empty">
              <strong>{!activeCompanyId ? 'Select a company' : filtered ? 'No matching records' : pending ? 'No batches awaiting a sample' : 'No retention samples recorded'}</strong>
              <p>{!activeCompanyId ? 'Choose the company whose register you want to view.' : filtered ? 'Clear the filters to see other records.' : pending ? 'Check that the batch has an official number in Batch Planning and is marked complete in Production.' : 'Samples recorded from completed batches appear here.'}</p>
              {activeCompanyId && pending && !filtered && <Button variant="secondary" onClick={() => setPending(false)}>View recorded samples</Button>}
            </div>
          ) : pending ? (
            <table className="ci-table">
              <thead><tr><th>Batch</th><th>Product</th><th>Sales Order</th><th>Action</th></tr></thead>
              <tbody>{samples.map((batch) => (
                <tr key={batch.id}>
                  <td><strong>{batch.batchNo}</strong></td>
                  <td>{batch.productName}<small>{[batch.productCode, batch.packSize].filter(Boolean).join(' · ')}</small></td>
                  <td>{batch.orderNumber}</td>
                  <td>{canEditSamples ? <Button size="sm" disabled={saving || (logOpen && selectedBatch?.id === batch.id)} onClick={() => openLog(batch)}>{logOpen && selectedBatch?.id === batch.id ? 'Selected' : 'Record sample'}</Button> : <span style={{ color: '#94a3b8', fontSize: 12 }}>View only</span>}</td>
                </tr>
              ))}</tbody>
            </table>
          ) : (
            <table className="ci-table">
              <thead><tr><th>Batch Number</th><th>Product</th><th>Retained Qty</th><th>Storage Location</th><th>Product Expiry</th><th>Status</th><th>Actions</th></tr></thead>
              <tbody>
                {samples.map((sample) => (
                  <tr key={sample.id}>
                    <td><strong className="control-sample-batch">{sample.batchNo}</strong>{sample.arNo && <small>AR {sample.arNo}</small>}</td>
                    <td><strong>{sample.productName}</strong><small>{[sample.productCode, sample.packSize].filter(Boolean).join(' · ')}</small></td>
                    <td>{sample.sampleQty} {sample.unit}</td>
                    <td>{sample.storageLocation || '—'}</td>
                    <td>{sample.expDate || '—'}</td>
                    <td><SampleStatus status={sample.status} /></td>
                    <td><div className="control-samples-actions">
                      <Button size="sm" variant="secondary" onClick={() => setDetails(sample)}>View</Button>
                      {canEditSamples && sample.status !== 'DISPOSED' && <>
                        <Button size="sm" variant="secondary" onClick={() => openSampleChange('edit', sample)}>Edit</Button>
                        <Button size="sm" variant="secondary" onClick={() => openDisposal(sample)}>Record disposal</Button>
                        <Button size="sm" variant="danger" onClick={() => openSampleChange('delete', sample)}>Delete</Button>
                      </>}
                    </div></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {!loading && !error && (page > 1 || result.hasNext) && (
        <nav className="control-samples-actions" aria-label="Control sample pages">
          <span>Page {page} · {result.count} records</span>
          <Button variant="secondary" disabled={page === 1} onClick={() => setPage(page - 1)}>Previous</Button>
          <Button variant="secondary" disabled={!result.hasNext} onClick={() => setPage(page + 1)}>Next</Button>
        </nav>
      )}

      {logOpen && !selectedBatch && (
        <Modal title="Log unlinked sample" subheader="Use the actual batch and storage details." size="lg" onClose={saving ? undefined : () => setLogOpen(false)}>
          <form className="control-samples-form" onSubmit={saveSample}>
            {formError && <Alert type="error">{formError}</Alert>}
            <div className="control-samples-field-grid">
              {SAMPLE_FIELDS.map((field) => renderField(field.name === 'expDate' ? { ...field, required: true } : field))}
            </div>
            <label>Notes<textarea className="ci-input" name="notes" rows={3} maxLength={2000} /></label>
            <div className="control-samples-actions">
              <Button variant="secondary" type="button" disabled={saving} onClick={() => setLogOpen(false)}>Cancel</Button>
              <Button type="submit" loading={saving}>Register sample</Button>
            </div>
          </form>
        </Modal>
      )}

      {editingSample && (
        <Modal
          title="Edit sample record"
          subheader={`Batch ${editingSample.batchNo} · ${editingSample.productName}`}
          size="lg"
          onClose={saving ? undefined : () => setEditingSample(null)}
        >
          <form className="control-samples-form" onSubmit={saveSampleChanges}>
            {formError && <Alert type="error">{formError}</Alert>}
            <div className="control-samples-field-grid">
              {SAMPLE_FIELDS.filter(({ name }) => !['batchNo', 'productName', 'productCode'].includes(name)).map((field) =>
                renderField(field, editingSample)
              )}
            </div>
            <label>Notes<textarea className="ci-input" name="notes" rows={3} maxLength={2000} defaultValue={editingSample.notes} /></label>
            <div className="control-samples-actions">
              <Button variant="secondary" disabled={saving} onClick={() => setEditingSample(null)}>Cancel</Button>
              <Button type="submit" loading={saving}>Save changes</Button>
            </div>
          </form>
        </Modal>
      )}

      {disposalTarget && (
        <Modal title={`Discard sample · ${disposalTarget.batchNo}`} onClose={saving ? undefined : () => setDisposalTarget(null)}>
          <form className="control-samples-form" onSubmit={recordDisposal}>
            <p>Record disposal of <strong>{disposalTarget.sampleQty} {disposalTarget.unit}</strong> of {disposalTarget.productName} after physical disposal and the required sign-off.</p>
            {formError && <Alert type="error">{formError}</Alert>}
            <label>Disposal remarks *
              <textarea className="ci-input" rows={3} maxLength={2000} required value={remarks} onChange={(event) => setRemarks(event.target.value)} />
            </label>
            <div className="control-samples-actions">
              <Button variant="secondary" type="button" disabled={saving} onClick={() => setDisposalTarget(null)}>Cancel</Button>
              <Button type="submit" loading={saving} disabled={!remarks.trim()}>Confirm discard</Button>
            </div>
          </form>
        </Modal>
      )}

      {details && (
        <Modal title={`Batch ${details.batchNo}`} subheader={details.productName} size="lg" onClose={() => setDetails(null)}>
          <SampleStatus status={details.status} />
          <dl className="control-samples-field-grid control-samples-details">
            {[
              ['Product code', details.productCode], ['Pack size', details.packSize],
              ['Retained quantity', `${details.sampleQty} ${details.unit}`], ['Storage location', details.storageLocation],
              ['Manufacturing date', details.mfgDate], ['Product expiry', details.expDate],
              ['AR number', details.arNo], ['Tested by', details.testedBy],
              ['Logged at', details.loggedAt && new Date(details.loggedAt).toLocaleString()],
              ['Notes', details.notes],
              ...(details.status === 'DISPOSED' ? [['Disposal date', details.disposalDate], ['Disposal remarks', details.disposalRemarks]] : []),
            ].map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value || '—'}</dd></div>)}
          </dl>
        </Modal>
      )}
    </div>
  )
}
