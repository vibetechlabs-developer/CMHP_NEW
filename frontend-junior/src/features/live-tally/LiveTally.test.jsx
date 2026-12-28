import { afterEach, describe, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import LiveTally from './LiveTally'
import api from '../../api/axios'

vi.mock('react-redux', () => ({ useSelector: () => 2 }))
vi.mock('../../api/axios', () => ({ default: { get: vi.fn() } }))

afterEach(() => { cleanup(); vi.clearAllMocks() })

describe('Live Tally', () => {
  it.each([['Sales vouchers', 'sales'], ['Purchase vouchers', 'purchases']])(
    'loads the separate %s report', async (label, resource) => {
      api.get.mockImplementation(url => Promise.resolve({ data: url.endsWith('company/')
        ? { company: { Name: 'CMHP PRIVATE LIMITED' }, connected_at: '2026-04-01T10:00:00Z' }
        : { results: [{ id: '42', date: '2026-04-01', number: '42', party: 'Party',
          ledger: 'Goods', taxable: '100', gst: '18', total: '118' }], next_offset: null } }))
      render(<LiveTally />)
      fireEvent.click(await screen.findByRole('button', { name: label }))
      expect(await screen.findByText('Goods')).toBeTruthy()
      expect(api.get.mock.calls.some(([url, config]) => url.endsWith(resource + '/') &&
        Boolean(config.params.from) && Boolean(config.params.to))).toBe(true)
    },
  )
  it('shows verified company and reads ledger balances', async () => {
    api.get.mockImplementation(url => Promise.resolve({ data: url.endsWith('company/')
      ? { company: { Name: 'CMHP PRIVATE LIMITED' } }
      : { results: [{ Name: 'Customer', Parent: 'Sundry Debtors', OpeningBalance: '10', ClosingBalance: '20' }], next_offset: null } }))
    render(<LiveTally />)
    expect(await screen.findByText('CMHP PRIVATE LIMITED', { selector: 'strong' })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Ledgers' }))
    expect(await screen.findByText('Customer')).toBeTruthy()
    expect(screen.getByText('Opening balance')).toBeTruthy()
    expect(api.get.mock.calls.every(([url]) => url.includes('/companies/2/live-tally/'))).toBe(true)
  })

  it('shows connection failure without exposing report tabs', async () => {
    api.get.mockRejectedValue({ response: { data: { detail: 'Cannot read Tally.' } } })
    render(<LiveTally />)
    expect(await screen.findByRole('alert')).toHaveProperty('textContent', 'Cannot read Tally.')
    expect(screen.queryByRole('button', { name: 'Day Book' })).toBeNull()
  })

  it('requests vouchers one date at a time', async () => {
    api.get.mockImplementation(url => Promise.resolve({ data: url.endsWith('company/')
      ? { company: { Name: 'CMHP PRIVATE LIMITED' } }
      : { results: [{ id: '42', date: '2026-04-01', number: '1', type: 'Sales' }], next_offset: null } }))
    render(<LiveTally />)
    await screen.findByRole('button', { name: 'Day Book' })
    fireEvent.click(screen.getByRole('button', { name: 'Day Book' }))
    await screen.findByRole('button', { name: 'Details' })
    await waitFor(() => expect(api.get.mock.calls.some(([url, config]) =>
      url.endsWith('vouchers/') && Boolean(config.params.date))).toBe(true))
  })

  it('trims the voucher ID for details and preserves the date', async () => {
    api.get.mockImplementation((url) => Promise.resolve({ data: url.endsWith('company/')
      ? { company: { Name: 'CMHP PRIVATE LIMITED' } }
      : url.endsWith('vouchers/')
        ? { results: [{ id: ' 17378 ', date: '2026-04-01', number: '1', type: 'Sales' }], next_offset: null }
        : { number: '1', date: '2026-04-01', entries: [] } }))
    render(<LiveTally />)
    fireEvent.click(await screen.findByRole('button', { name: 'Day Book' }))
    fireEvent.click(await screen.findByRole('button', { name: 'Details' }))
    await waitFor(() => expect(api.get).toHaveBeenCalledWith(
      '/v1/companies/2/live-tally/vouchers/17378/',
      expect.objectContaining({ params: { date: '2026-04-01' } }),
    ))
  })

  it('does not request details for an invalid voucher ID', async () => {
    api.get.mockImplementation(url => Promise.resolve({ data: url.endsWith('company/')
      ? { company: { Name: 'CMHP PRIVATE LIMITED' } }
      : { results: [{ id: ' 12x ', date: '2026-04-01', number: '1' }], next_offset: null } }))
    render(<LiveTally />)
    fireEvent.click(await screen.findByRole('button', { name: 'Day Book' }))
    fireEvent.click(await screen.findByRole('button', { name: 'Details' }))
    expect(await screen.findByRole('alert')).toHaveProperty('textContent', 'This voucher has an invalid Tally MasterID. Refresh the voucher list.')
    expect(api.get.mock.calls.some(([url]) => url.includes('vouchers/') && !url.endsWith('vouchers/'))).toBe(false)
  })

  it('shows the exact company verified by the ERP company mapping', async () => {
    api.get.mockResolvedValue({ data: { company: { Name: 'Other company' } } })
    render(<LiveTally />)
    expect(await screen.findByText('Other company', { selector: 'strong' })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Sales invoices' })).toBeTruthy()
  })

  it('renders Tej Biocare when that ERP company is mapped to its own Tally company', async () => {
    api.get.mockResolvedValue({ data: { company: { Name: 'TEJ BIOCARE' } } })
    render(<LiveTally />)
    expect(await screen.findByText('TEJ BIOCARE', { selector: 'strong' })).toBeTruthy()
    expect(screen.getByText('TEJ BIOCARE · Tally ERP 9')).toBeTruthy()
  })

  it('opens the protected sales workflow inside the live workspace', async () => {
    api.get.mockImplementation(url => Promise.resolve({ data: url.endsWith('company/')
      ? { company: { Name: 'CMHP PRIVATE LIMITED' } }
      : { ready: true, enabled: true, company: 'CMHP PRIVATE LIMITED' } }))
    render(<LiveTally />)
    fireEvent.click(await screen.findByRole('button', { name: 'Sales invoices' }))
    expect(await screen.findByText('Sales posting access')).toBeTruthy()
    await waitFor(() => expect(api.get).toHaveBeenCalledWith('/v1/companies/2/live-tally-sales/',
      expect.objectContaining({ timeout: 25000 })))
    expect(screen.getByRole('button', { name: 'Scan invoices' }).disabled).toBe(false)
  })

  it('retains invoice access without granting report access', async () => {
    api.get.mockImplementation(url => url.endsWith('company/')
      ? Promise.reject({ response: { status: 403 } })
      : Promise.resolve({ data: { ready: true, enabled: true, company: 'CMHP PRIVATE LIMITED' } }))
    render(<LiveTally />)
    expect(await screen.findByText('Sales posting access')).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Ledgers' })).toBeNull()
    expect(screen.getByText('Company reports require Live Tally page access.')).toBeTruthy()
  })
})
