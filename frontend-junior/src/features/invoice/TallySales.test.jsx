import { expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import api from '../../api/axios'
import TallySales from './TallySales'

it('previews a persisted dispatch-confirmed invoice and requires review before posting', async () => {
  vi.clearAllMocks()
  api.get.mockResolvedValueOnce({ data: { ready: true, enabled: true, company: 'CMHP PRIVATE LIMITED' } })
    .mockResolvedValueOnce({ data: { results: [{ id: 42, number: 'INV-1', status: 'COMPLETED', has_sheet: true }] } })
    .mockResolvedValueOnce({ data: { eligible: true, reason: 'Confirmed dispatch evidence found.' } })
  api.post.mockResolvedValueOnce({ data: { token: 'test', bill: {
    reference: 'INV-1', total: '1400.00', entries: [],
  } } })
  render(<TallySales companyId={3} admin />)
  fireEvent.click(screen.getByText('Tally Sales'))
  fireEvent.click(screen.getByText('Check connection'))
  fireEvent.change(await screen.findByLabelText('Saved invoice'), { target: { value: '42' } })
  fireEvent.click(await screen.findByText('Check ledgers & preview'))
  const post = await screen.findByRole('button', { name: /Confirm & post/ })
  expect(post.disabled).toBe(true)
  fireEvent.click(screen.getByLabelText(/I checked the company/))
  expect(post.disabled).toBe(false)
  expect(api.post).toHaveBeenCalledWith('/v1/companies/3/tally-sales/',
    { action: 'preview', id: 42, token: undefined }, expect.anything())
  expect(api.post).toHaveBeenCalledTimes(1)
  cleanup()
  vi.clearAllMocks()
})

vi.mock('../../api/axios', () => ({ default: { get: vi.fn(), post: vi.fn() } }))

it('blocks a completed invoice without confirmed dispatch evidence', async () => {
  api.get.mockResolvedValueOnce({ data: { ready: true, enabled: true } })
    .mockResolvedValueOnce({ data: { results: [{ id: 7, number: 'INV-7', status: 'COMPLETED', has_sheet: true }] } })
    .mockResolvedValueOnce({ data: { eligible: false, reason: 'No current confirmed dispatch evidence.' } })
  render(<TallySales companyId={3} />)
  fireEvent.click(screen.getByText('Tally Sales'))
  fireEvent.click(screen.getByText('Check connection'))
  fireEvent.change(await screen.findByLabelText('Saved invoice'), { target: { value: '7' } })
  expect(await screen.findByText('No current confirmed dispatch evidence.')).toBeTruthy()
  expect(screen.queryByText('Check ledgers & preview')).toBeNull()
  expect(api.post).not.toHaveBeenCalled()
  cleanup()
  vi.clearAllMocks()
})

it('explains incomplete saved invoices without requesting a preview', async () => {
  api.get.mockResolvedValueOnce({ data: { ready: true, enabled: true } })
    .mockResolvedValueOnce({ data: { results: [{ id: 8, status: 'SAVED', has_sheet: true }] } })
  render(<TallySales companyId={3} />)
  fireEvent.click(screen.getByText('Tally Sales'))
  fireEvent.click(screen.getByText('Check connection'))
  fireEvent.change(await screen.findByLabelText('Saved invoice'), { target: { value: '8' } })
  expect(await screen.findByText(/completed invoice with a saved sheet/)).toBeTruthy()
  expect(api.post).not.toHaveBeenCalled()
  cleanup()
  vi.clearAllMocks()
})

it('shows a read-only connection without allowing posting for unmapped companies', async () => {
  api.get.mockResolvedValueOnce({ data: { code: 'QA', ready: false, enabled: false, message: 'Read only.' } })
  render(<TallySales companyId={3} />)
  fireEvent.click(screen.getByText('Tally Sales'))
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
  fireEvent.click(screen.getByText('Tally Sales'))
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
  api.get.mockResolvedValueOnce({ data: { ready: true, enabled: true } })
    .mockResolvedValueOnce({ data: { results: [{ id: 42, status: 'COMPLETED', has_sheet: true }] } })
    .mockResolvedValueOnce({ data: { eligible: true } })
  api.post.mockResolvedValueOnce({ data: { token: 'test', bill: {
    reference: 'INV-1', total: '1400.00', entries: [],
  } } }).mockResolvedValueOnce({ data: {} })
  render(<TallySales companyId={3} admin />)
  fireEvent.click(screen.getByText('Tally Sales'))
  fireEvent.click(screen.getByText('Check connection'))
  fireEvent.change(await screen.findByLabelText('Saved invoice'), { target: { value: '42' } })
  fireEvent.click(await screen.findByText('Check ledgers & preview'))
  fireEvent.click(await screen.findByLabelText(/I checked the company/))
  fireEvent.click(screen.getByRole('button', { name: /Confirm & post/ }))
  expect(await screen.findByText(/Result unknown/)).toBeTruthy()
  expect(screen.queryByText(/Verified sample voucher/)).toBeNull()
  cleanup()
})

it('opens read-only sync history and pages within the selected company', async () => {
  api.get.mockResolvedValueOnce({ data: { count: 21, page: 1, pages: 2, results: [] } })
    .mockResolvedValueOnce({ data: { count: 21, page: 2, pages: 2, results: [] } })
  render(<TallySales companyId={3} admin />)
  fireEvent.click(screen.getByText('Tally Sales'))
  fireEvent.click(screen.getByText('Sync history'))
  fireEvent.click(await screen.findByText('Next'))
  expect(await screen.findByText(/Page 2 of 2/)).toBeTruthy()
  expect(api.get).toHaveBeenLastCalledWith('/v1/companies/3/tally-history/',
    expect.objectContaining({ params: { page: 2 } }))
  cleanup()
})
