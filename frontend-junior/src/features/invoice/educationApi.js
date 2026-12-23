import api from '../../api/axios'

export async function educationRequest(companyId, action, values = {}) {
  const body = values.file ? new FormData() : { action, ...values }
  if (values.file) {
    body.append('action', action)
    for (const [key, value] of Object.entries(values)) body.append(key, value)
  }
  try {
    const { data } = await api.post('/v1/companies/' + companyId + '/tally-education/', body, { timeout: 180000 })
    return data
  } catch (err) {
    const detail = err.response?.data?.detail
    throw new Error(typeof detail === 'string' ? detail : 'Could not confirm the result. Check the ERP server and sync history.')
  }
}
