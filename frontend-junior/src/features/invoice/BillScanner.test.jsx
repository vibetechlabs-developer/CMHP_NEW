import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import api from '../../api/axios'
import BillScanner from './BillScanner'

vi.mock('../../api/axios', () => ({ default: { get: vi.fn(), post: vi.fn() } }))
afterEach(() => { cleanup(); vi.clearAllMocks() })

it('saves, preflights and sends a reviewed education scan with one push', async () => {
  const company = 'CMHP PHARMA TEST'
  const bill = { kind: 'Purchase', number: 'INV-101', date: '2026-04-01', party: 'ABC Pharma',
    items: [{ name: 'TEST PRODUCT 001', qty: '100', rate: '50', gst: '0', disc: '0' }],
    gstin: '', round_off: '0', total: '5000', tax: 'None' }
  const row = { id: 7, version: 1, status: 'Draft', data: bill, reasons: [] }
  api.get.mockResolvedValue({ data: { code: 'CMHP', company, education: true, enabled: true, rows: [] } })
  api.post.mockResolvedValueOnce({ data: { ...bill, text: '', warnings: [] } })
    .mockResolvedValueOnce({ data: row })
    .mockResolvedValueOnce({ data: { token: 'signed', bill: { company, total: '5000.00' } } })
    .mockResolvedValueOnce({ data: { ...row, status: 'Posted', voucher: 'QA-7' } })
  render(<BillScanner companyId={3}/>)
  fireEvent.click(screen.getByText('Scan Bill'))
  await screen.findByText('Scan sample bill')
  fireEvent.change(document.querySelector('input[type=file]'), { target: { files: [new File(['x'], 'bill.png')] } })
  await screen.findByDisplayValue('ABC Pharma')
  const push = screen.getByText('Push to Tally')
  expect(push.disabled).toBe(true)
  fireEvent.click(screen.getByRole('checkbox'))
  fireEvent.click(push)
  fireEvent.click(push)
  await screen.findByText('Posted QA-7')
  expect(api.post.mock.calls.slice(1).map(call => call[1].action)).toEqual(['save','preview','post'])
  expect(api.post.mock.calls[3][1]).toEqual({ action: 'post', id: 7, version: 1, confirmed: true, token: 'signed' })
})

it('shows exact mixed GST and keeps the educational sample separate', async () => {
  const items = [[2,20,5],[1,85,5],[2,18,5],[1,120,12],[3,22,5]]
    .map(([qty, rate, gst], i) => ({ name: 'Item '+i, qty, rate, gst, disc: '0' }))
  const data = { kind: 'Purchase', number: 'GST-1', date: '2026-04-01', party: 'Sample',
    items, gstin: '', round_off: '0', total: '372.75', tax: 'Local' }
  api.get.mockResolvedValue({ data: { code: 'CMHP', company: 'QA', enabled: true, education: true,
    rows: [{ id: 2, status: 'Draft', data, reasons: ['Zero GST only'] }] } })
  render(<BillScanner companyId={3}/>)
  fireEvent.click(screen.getByText('Scan Bill'))
  fireEvent.click(await screen.findByText('Try a sample · Purchase'))
  expect(screen.getByDisplayValue('DEMO-101')).toBeTruthy()
  fireEvent.click(screen.getByText('Scan history'))
  expect(await screen.findByText(/Draft only · Zero GST only/)).toBeTruthy()
  const confirm = vi.spyOn(window,'confirm').mockReturnValue(true)
  fireEvent.click(screen.getByText('View'))
  confirm.mockRestore()
  expect(screen.getByText('Total ₹372.75')).toBeTruthy()
})

it('requires review before preview and posts only a confirmed saved draft', async () => {
  const bill = { kind: 'Purchase', number: 'TEST-122', date: '2026-04-01', party: 'ABC Pharma',
    items: [{ name: 'Strip', qty: '10', rate: '20', gst: '0', disc: '0' }],
    gstin: '', round_off: '0', total: '200', tax: 'None' }
  const draft = { id: 5, version: 1, status: 'Draft', data: bill }
  api.get.mockResolvedValue({ data: { code: 'CMHP', company: 'QA', enabled: true, rows: [] } })
  api.post.mockResolvedValueOnce({ data: { ...bill, text: 'Original', warnings: [] } })
    .mockResolvedValueOnce({ data: draft })
    .mockResolvedValueOnce({ data: { token: 'signed', bill: { company: 'QA', total: '200', entries: [] } } })
    .mockResolvedValueOnce({ data: { ...draft, status: 'Posted', voucher: 'QA-9' } })
  render(<BillScanner companyId={3}/>)
  fireEvent.click(screen.getByText('Scan Bill'))
  await screen.findByText('CMHP → QA')
  fireEvent.change(document.querySelector('input[type=file]'), { target: { files: [new File(['x'], 'bill.png')] } })
  await screen.findByDisplayValue('ABC Pharma')
  expect(screen.getByText('Preview entry').disabled).toBe(true)
  fireEvent.click(screen.getByRole('checkbox'))
  fireEvent.click(screen.getByText('Preview entry'))
  const post = await screen.findByText(/Push to Tally ·/)
  expect(api.post).toHaveBeenCalledTimes(3)
  fireEvent.click(post)
  await waitFor(() => expect(screen.getByText('Posted QA-9')).toBeTruthy())
  expect(api.post.mock.calls[3][1]).toEqual({ action: 'post', id: 5, version: 1, confirmed: true, token: 'signed' })
})
