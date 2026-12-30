import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import api from '../../api/axios'
import TallySales from './TallySales'

vi.mock('../../api/axios', () => ({ default: { get: vi.fn(), post: vi.fn() } }))
afterEach(() => { cleanup(); vi.resetAllMocks() })

const url = '/v1/companies/2/live-tally-sales/'
const invoice = id => ({ id, number: 'INV-' + id, customer: 'Customer', date: '2026-11-01',
  total: '1180', status: 'COMPLETED', has_sheet: true })
const preview = id => ({ token: 'signed-' + id, bill: { company: 'CMHP PRIVATE LIMITED',
  reference: 'INV-' + id, date: '2026-11-01', party: 'Customer', total: '1180',
  entries: [{ role: 'party', ledger: 'Customer', amount: '-1180' }] } })
const response = data => ({ data })

async function openAndConnect() {
  api.get.mockResolvedValueOnce(response({ ready: true, enabled: true, company: 'CMHP PRIVATE LIMITED' }))
  render(<TallySales companyId={2} />)
  fireEvent.click(screen.getByText('Live Tally Sales'))
  fireEvent.click(screen.getByText('Refresh connection'))
  await screen.findByText('Connected')
}

it('uses the exact company returned by the ERP company mapping', async () => {
  api.get.mockResolvedValueOnce(response({ ready: true, enabled: true, company: 'Other' }))
  render(<TallySales companyId={2} />)
  fireEvent.click(screen.getByText('Live Tally Sales'))
  fireEvent.click(screen.getByText('Refresh connection'))
  await screen.findByText('Connected')
  expect(screen.getByText('Other · Production accounting')).toBeTruthy()
  expect(screen.getByText('Scan invoices').disabled).toBe(false)
  expect(api.post).not.toHaveBeenCalled()
})

it('scans, selects only eligible invoices and requires review and confirmation', async () => {
  await openAndConnect()
  api.get.mockResolvedValueOnce(response({ results: [invoice(1), invoice(2), invoice(3)] }))
    .mockResolvedValueOnce(response({ status: 'pending' }))
    .mockResolvedValueOnce(response({ status: 'blocked', reason: 'Dispatch missing' }))
    .mockResolvedValueOnce(response({ status: 'posted', voucher: 'V-3' }))
  api.post.mockResolvedValueOnce(response(preview(1))).mockResolvedValueOnce(response(preview(1)))
  fireEvent.click(screen.getByText('Scan invoices'))
  await screen.findByText('Dispatch missing')
  await screen.findByText('· V-3')
  expect(screen.getByLabelText('Select INV-2').disabled).toBe(true)
  expect(screen.getByLabelText('Select INV-3').disabled).toBe(true)
  fireEvent.click(screen.getByLabelText(/Select all eligible/))
  fireEvent.click(screen.getByText('Review selected (1)'))
  const push = await screen.findByText('Push to Live Tally')
  expect(push.disabled).toBe(true)
  expect(api.post).toHaveBeenCalledTimes(2)
  expect(api.post).toHaveBeenCalledWith(url, { action: 'preview', id: 1 }, expect.anything())
  fireEvent.click(screen.getByLabelText(/I checked the company/))
  expect(push.disabled).toBe(false)
})

it('stops the batch after an uncertain post and never retries it', async () => {
  await openAndConnect()
  api.get.mockResolvedValueOnce(response({ results: [invoice(1), invoice(2)] }))
    .mockResolvedValueOnce(response({ status: 'pending' }))
    .mockResolvedValueOnce(response({ status: 'pending' }))
  api.post.mockImplementation(async (_url, data) => {
    if (data.action === 'post') throw new Error('timeout')
    return response(preview(data.id))
  })
  fireEvent.click(screen.getByText('Scan invoices'))
  await screen.findByLabelText('Select INV-2')
  await waitFor(() => expect(screen.getByLabelText('Select INV-2').disabled).toBe(false))
  fireEvent.click(screen.getByLabelText(/Select all eligible/))
  fireEvent.click(screen.getByText('Review selected (2)'))
  await screen.findByLabelText(/I checked the company/)
  fireEvent.click(screen.getByLabelText(/I checked the company/))
  fireEvent.click(screen.getByText('Push to Live Tally'))
  await screen.findByText(/Posting could not be confirmed/)
  await screen.findByText(/Not attempted/)
  expect(api.post.mock.calls.filter(([, data]) => data.action === 'post')).toHaveLength(1)
})

it('keeps administrative sync history available in the live workspace', async () => {
  api.get.mockResolvedValueOnce(response({ count: 21, page: 1, pages: 2, results: [] }))
    .mockResolvedValueOnce(response({ count: 21, page: 2, pages: 2, results: [] }))
  render(<TallySales companyId={2} admin />)
  fireEvent.click(screen.getByText('Live Tally Sales'))
  fireEvent.click(screen.getByText('Sync history'))
  fireEvent.click(await screen.findByText('Next'))
  await screen.findByText(/Page 2 of 2/)
  expect(api.get).toHaveBeenLastCalledWith('/v1/companies/2/tally-history/',
    expect.objectContaining({ params: { page: 2 } }))
})
