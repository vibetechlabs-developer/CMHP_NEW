import { useEffect, useState } from 'react'
import api from '../../api/axios'
import Modal from '../inventory/components/Modal'
import Button from '../../components/Button'

const labels = {
  sales: 'Sales', purchase: 'Purchase', cgst: 'Output CGST',
  sgst: 'Output SGST', igst: 'Output IGST', packing: 'Packing', rounding: 'Round off',
  input_cgst: 'Input CGST', input_sgst: 'Input SGST', input_igst: 'Input IGST',
}
const selectStyle = { display: 'block', width: '100%', padding: 9, border: '1px solid #bbcddd', borderRadius: 6, background: '#fff' }

export default function TallySettings({ companyId, close, saved, education = false }) {
  const url = `/v1/companies/${companyId}/${education ? 'tally-education-settings' : 'tally-settings'}/`
  const [info, setInfo] = useState(null)
  const [form, setForm] = useState({})
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [refresh, setRefresh] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    setInfo(null)
    setError('')
    api.get(url, { signal: controller.signal, timeout: 25000 }).then(({ data }) => {
      if (controller.signal.aborted) return
      setInfo(data)
      setForm({ operators: [], ...data.current })
    }).catch(err => {
      if (!controller.signal.aborted) setError(err.response?.data?.detail || 'Settings unavailable. Retry or check administrator access.')
    })
    return () => controller.abort()
  }, [url, refresh])

  async function save(disable = false) {
    setBusy(true)
    setError('')
    try {
      const body = disable ? { company: info.current.company, disable: true, operators: [] } : form
      await api.post(url, { ...body, version: info.version }, { timeout: 25000 })
      saved()
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not confirm save. Refresh settings to check.')
    } finally {
      setBusy(false)
    }
  }

  const selected = form.operators || []
  const ready = info && !info.warning && info.companies.includes(form.company)
  return <Modal title="Tally Settings" maxWidth="660px" onClose={() => !busy && close()}
    footer={<>
      <Button variant="secondary" disabled={busy} onClick={close}>Back</Button>
      {info?.current.operators?.length > 0 && <Button variant="secondary" disabled={busy} onClick={() => save(true)}>Disable posting</Button>}
      <Button disabled={busy || !ready || (selected.length > 0 && (!form.confirm || !form.sales))}
        onClick={() => save()}>{selected.length ? 'Save & enable posting' : 'Save read-only mapping'}</Button>
    </>}>
    <div style={{ display: 'grid', gap: 16, fontSize: 14, lineHeight: 1.6 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <strong>{info?.code || 'ERP'} · {education ? 'Educational Tally settings' : 'Local Tally endpoint 127.0.0.1:9000'}</strong>
        <Button variant="secondary" disabled={busy} onClick={() => setRefresh(n => n+1)}>Refresh from Tally</Button>
      </div>
      {!info && !error && <div role="status">Reading companies and ledgers…</div>}
      {info && <>
        <div style={{ padding: 12, background: '#eff6ff', borderRadius: 8 }}>
          <strong>Current mapping · {info.current.company || 'Not set'}</strong>
          <div>{info.warning || 'Connected. Select the company, then check each matching ledger.'}</div>
        </div>
        <label>Tally company
          <select style={selectStyle} value={info.companies.includes(form.company) ? form.company : ''}
            onChange={e => setForm({ company: e.target.value, operators: [] })}>
            <option value="">Select company</option>
            {info.companies.map(name => <option key={name}>{name}</option>)}
          </select>
        </label>
        {ready && <>
          <div role="status">
            {Object.entries(labels).filter(([key]) => !form[key]).length
              ? 'Unmapped roles · ' + Object.entries(labels).filter(([key]) => !form[key]).map(([, label]) => label).join(', ')
              : 'All accounting roles are mapped.'}
            <div>Posting requires the roles used by each invoice. Select the actual input or output ledger for each GST role.</div>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(210px,1fr))', gap: 12 }}>
            {Object.entries(labels).map(([key, label]) => {
              const choices = info.options[key] || []
              return <label key={key}>{label}
                <select style={selectStyle} value={form[key] || ''}
                  onChange={e => setForm({ ...form, [key]: e.target.value, confirm: false })}>
                  <option value="">{choices.length ? 'Not mapped' : 'No matching ledger'}</option>
                  {form[key] && !choices.includes(form[key]) && <option value={form[key]}>Missing · {form[key]}</option>}
                  {choices.map(name => <option key={name}>{name}</option>)}
                </select>
              </label>
            })}
          </div>
          <div>
            <strong>{education ? 'Test voucher access · only mapped administrators can push from this demo' :
              'Sales posting permissions · includes test scans in the local test company'}</strong>
            <div>Leave everyone unchecked for read-only access. Invoice edit permission is also required.</div>
            {Object.entries(info.users).map(([key, name]) => {
              const id = Number(key)
              return <label key={key} style={{ display: 'inline-flex', gap: 6, marginRight: 16 }}>
                <input type="checkbox" checked={selected.includes(id)}
                  onChange={e => setForm({ ...form, confirm: false, operators: e.target.checked
                    ? [...selected, id] : selected.filter(x => x !== id) })} />{name}
              </label>
            })}
          </div>
          {selected.length > 0 && <label>
            <input type="checkbox" checked={!!form.confirm} onChange={e => setForm({ ...form, confirm: e.target.checked })} />
            {' '}Allow {selected.length} operator(s) to create real sales vouchers in {form.company}.
          </label>}
        </>}
      </>}
      {error && <div role="alert" style={{ color: '#9b281d' }}>{error}</div>}
    </div>
  </Modal>
}
