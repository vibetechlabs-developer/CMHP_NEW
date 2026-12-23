import { expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import api from '../../api/axios'
import TallySales from './TallySales'

it('previews a sample without an order and clears confirmation on rate change', async () => {
  vi.clearAllMocks()
  api.get.mockResolvedValueOnce({ data: { ready: true, sample: true, enabled: true, company: 'CMHP PHARMA TEST' } })
    .mockResolvedValueOnce({ data: { results: [] } })
  api.post.mockResolvedValueOnce({ data: { token: 'test', bill: {
    reference: 'CMHP-DEMO-001', sample: { qty: 20, rate: 70 }, total: '1400.00', entries: [],
  } } })
  render(<TallySales companyId={3} admin />)
  fireEvent.click(screen.getByText('Tally'))
  fireEvent.click(screen.getByText('Check connection'))
  fireEvent.click(await screen.findByText('Try a sample bill'))
  fireEvent.click(screen.getByText('Preview test bill'))
  await screen.findByText(/Post test voucher/)
  fireEvent.change(screen.getByLabelText('Rate (₹)'), { target: { value: '65' } })
  expect(screen.queryByText(/Post test voucher/)).toBeNull()
  expect(api.post).toHaveBeenCalledTimes(1)
  expect(api.post.mock.calls[0][1].action).toBe('preview')
  cleanup()
  vi.clearAllMocks()
})

vi.mock('../../api/axios', () => ({ default: { get: vi.fn(), post: vi.fn() } }))

it('shows a read-only connection without allowing posting for unmapped companies', async () => {
  api.get.mockResolvedValueOnce({ data: { code: 'QA', ready: false, enabled: false, message: 'Read only.' } })
  render(<TallySales companyId={3} />)
  fireEvent.click(screen.getByText('Tally'))
  fireEvent.click(screen.getByText('Check connection'))
  expect(await screen.findByText('Read only.')).toBeTruthy()
  expect(api.get).toHaveBeenCalledWith('/v1/companies/3/tally-sales/')
  expect(screen.queryByText(/Confirm & post/)).toBeNull()
  expect(api.post).not.toHaveBeenCalled()
  cleanup()
})

it('loads ledgers and saves a read-only destination without posting', async () => {
  api.get.mockResolvedValueOnce({ data: {
    code: 'CMHP', current: {}, version: 0, users: { 1: 'Example' },
    companies: ['Test'], options: { sales: ['Sales Account'] },
  } }).mockResolvedValueOnce({ data: { ready: true, enabled: false, company: 'Test' } })
  api.post.mockResolvedValueOnce({ data: { version: 1 } })
  render(<TallySales companyId={3} admin />)
  fireEvent.click(screen.getByText('Tally'))
  fireEvent.click(screen.getByText('Tally Settings'))
  fireEvent.change(await screen.findByLabelText('Tally company'), { target: { value: 'Test' } })
  fireEvent.change(screen.getByLabelText('Sales'), { target: { value: 'Sales Account' } })
  fireEvent.click(screen.getByText('Save read-only mapping'))
  await waitFor(() => expect(api.post).toHaveBeenCalledWith('/v1/companies/3/tally-settings/',
    { company: 'Test', sales: 'Sales Account', confirm: false, operators: [], version: 0 }, expect.anything()))
  await screen.findByText(/Posting disabled/)
  cleanup()
})

it('does not confirm a post without a voucher number', async () => {
  api.get.mockResolvedValueOnce({ data: { ready: true, sample: true, enabled: true } })
    .mockResolvedValueOnce({ data: { results: [] } })
  api.post.mockResolvedValueOnce({ data: { token: 'test', bill: {
    reference: 'TEST', sample: { qty: 20, rate: 70 }, total: '1400.00', entries: [],
  } } }).mockResolvedValueOnce({ data: {} })
  render(<TallySales companyId={3} admin />)
  fireEvent.click(screen.getByText('Tally'))
  fireEvent.click(screen.getByText('Check connection'))
  fireEvent.click(await screen.findByText('Try a sample bill'))
  fireEvent.click(screen.getByText('Preview test bill'))
  fireEvent.click(await screen.findByText(/Post test voucher/))
  expect(await screen.findByText(/Result unknown/)).toBeTruthy()
  expect(screen.queryByText(/Verified sample voucher/)).toBeNull()
  cleanup()
})

it('opens read-only sync history and pages within the selected company', async () => {
  api.get.mockResolvedValueOnce({ data: { count: 21, page: 1, pages: 2, results: [] } })
    .mockResolvedValueOnce({ data: { count: 21, page: 2, pages: 2, results: [] } })
  render(<TallySales companyId={3} admin />)
  fireEvent.click(screen.getByText('Tally'))
  fireEvent.click(screen.getByText('Sync history'))
  fireEvent.click(await screen.findByText('Next'))
  expect(await screen.findByText(/Page 2 of 2/)).toBeTruthy()
  expect(api.get).toHaveBeenLastCalledWith('/v1/companies/3/tally-history/',
    expect.objectContaining({ params: { page: 2 } }))
  cleanup()
})
