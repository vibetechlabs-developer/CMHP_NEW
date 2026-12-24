import { afterEach, describe, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import LiveTally from './LiveTally'
import api from '../../api/axios'

vi.mock('react-redux', () => ({ useSelector: () => 2 }))
vi.mock('../../api/axios', () => ({ default: { get: vi.fn() } }))

afterEach(() => { cleanup(); vi.clearAllMocks() })

describe('Live Tally', () => {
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
    expect(screen.queryByRole('button', { name: 'Vouchers' })).toBeNull()
  })

  it('requests vouchers one date at a time', async () => {
    api.get.mockImplementation(url => Promise.resolve({ data: url.endsWith('company/')
      ? { company: { Name: 'CMHP PRIVATE LIMITED' } }
      : { results: [{ id: '42', date: '2026-04-01', number: '1', type: 'Sales' }], next_offset: null } }))
    render(<LiveTally />)
    await screen.findByRole('button', { name: 'Vouchers' })
    fireEvent.click(screen.getByRole('button', { name: 'Vouchers' }))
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
    fireEvent.click(await screen.findByRole('button', { name: 'Vouchers' }))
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
    fireEvent.click(await screen.findByRole('button', { name: 'Vouchers' }))
    fireEvent.click(await screen.findByRole('button', { name: 'Details' }))
    expect(await screen.findByRole('alert')).toHaveProperty('textContent', 'This voucher has an invalid Tally MasterID. Refresh the voucher list.')
    expect(api.get.mock.calls.some(([url]) => url.includes('vouchers/') && !url.endsWith('vouchers/'))).toBe(false)
  })
})
