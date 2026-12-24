import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import api from '../../api/axios'
import InvoiceTallyActions from './InvoiceTallyActions'

vi.mock('../../api/axios', () => ({ default: { get: vi.fn(), post: vi.fn() } }))
afterEach(() => { cleanup(); vi.resetAllMocks() })

const url = '/v1/companies/2/live-tally-sales/'
const invoice = { id: 42, number: 'CMHP/042', customer: 'Madhav Enterprises', date: '2026-11-01',
  total: '7670.00', status: 'COMPLETED', has_sheet: true }
const preview = { token: 'signed-test-preview', bill: {
  company: 'CMHP PRIVATE LIMITED', reference: 'CMHP/042', date: '2026-11-01',
  party: 'Madhav Enterprises', total: '7670.00', entries: [
    { role: 'party', ledger: 'Madhav Enterprises', amount: '-7670.00' },
    { role: 'sales', ledger: 'Sales Account', amount: '6500.00' },
    { role: 'cgst', ledger: 'Output CGST', amount: '585.00' },
    { role: 'sgst', ledger: 'Output SGST', amount: '585.00' },
  ],
} }

it('restores Scan Invoices, eligibility, selection and debit-credit review inside Invoice', async () => {
  api.get.mockImplementation((requestUrl, config) => {
    if (requestUrl === url && config?.params?.invoice_id === 42) {
      return Promise.resolve({ data: { status: 'pending', reason: 'Dispatch confirmed.' } })
    }
    if (requestUrl === url) {
      return Promise.resolve({ data: { ready: true, enabled: true,
        company: 'CMHP PRIVATE LIMITED', message: 'Tally company verified.' } })
    }
    if (requestUrl.endsWith('/invoice-history/')) {
      return Promise.resolve({ data: { results: [invoice] } })
    }
    return Promise.reject(new Error('Unexpected request'))
  })
  api.post.mockResolvedValue({ data: preview })

  render(<InvoiceTallyActions companyId={2} />)
  expect(screen.getByRole('button', { name: 'Live Tally Sales' })).toBeTruthy()
  expect(screen.getByRole('button', { name: 'Tally Educational Demo' })).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Live Tally Sales' }))

  expect(screen.getByRole('button', { name: 'Refresh connection' })).toBeTruthy()
  const scan = screen.getByRole('button', { name: 'Scan invoices' })
  expect(scan.disabled).toBe(true)
  fireEvent.click(screen.getByRole('button', { name: 'Refresh connection' }))
  await waitFor(() => expect(scan.disabled).toBe(false))
  fireEvent.click(scan)

  const invoiceCheckbox = await screen.findByRole('checkbox', { name: 'Select CMHP/042' })
  expect(screen.getByText('eligible')).toBeTruthy()
  fireEvent.click(invoiceCheckbox)
  fireEvent.click(screen.getByRole('button', { name: 'Review selected (1)' }))

  expect(await screen.findByText(/CMHP\/042 · 2026-11-01/)).toBeTruthy()
  expect(screen.getAllByText('Madhav Enterprises', { selector: 'td' })).toHaveLength(2)
  expect(screen.getByText('Sales Account')).toBeTruthy()
  expect(api.get).toHaveBeenCalledWith('/v1/companies/2/invoice-history/')
  expect(api.post).toHaveBeenCalledWith(url, { action: 'preview', id: 42 }, expect.anything())
})
