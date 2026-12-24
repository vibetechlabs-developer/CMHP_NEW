import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import api from '../../api/axios'
import TallyDemo from './TallyDemo'

vi.mock('../../api/axios', () => ({ default: { get: vi.fn(), post: vi.fn() } }))
afterEach(() => { cleanup(); vi.resetAllMocks() })
const click = name => fireEvent.click(screen.getByRole('button', { name }))

it('builds a balanced manual purchase and requests a dummy-company preview', async () => {
  api.post.mockResolvedValueOnce({ data: {
    id: 1, version: 1, token: 'signed-preview', bill: {
      company: 'CMHP PHARMA TEST', kind: 'Purchase', reference: 'DEMO-P-1',
      date: '2026-04-01', party: 'QA Supplier', total: '1180.00',
      entries: [
        { role: 'party', ledger: 'QA Supplier', amount: '1180.00' },
        { role: 'purchase', ledger: 'QA Purchase', amount: '-1000.00' },
        { role: 'input_cgst', ledger: 'QA Input CGST', amount: '-90.00' },
        { role: 'input_sgst', ledger: 'QA Input SGST', amount: '-90.00' },
      ],
    },
  } })
  render(<TallyDemo companyId={3} admin />)
  click('Tally Educational Demo')
  click('Manual entry / Scan bill')
  fireEvent.change(screen.getByLabelText('Supplier ledger'), { target: { value: 'QA Supplier' } })
  fireEvent.change(screen.getByLabelText('Invoice number'), { target: { value: 'DEMO-P-1' } })
  fireEvent.change(screen.getByLabelText('rate line 1'), { target: { value: '1000' } })
  fireEvent.change(screen.getByLabelText('name line 1'), { target: { value: 'Test medicine' } })
  fireEvent.change(screen.getByLabelText('gst line 1'), { target: { value: '18' } })
  await screen.findByText(/Net ₹1,180.00/)
  fireEvent.click(screen.getByLabelText(/I checked the party/))
  click('Add voucher to Day Book')
  click('Day Book (1)')
  expect(screen.getByText(/Purchase · QA Supplier · DEMO-P-1/)).toBeTruthy()
  click('Push to Tally')
  await waitFor(() => expect(api.post).toHaveBeenCalledOnce())
  expect(api.post.mock.calls[0][0]).toBe('/v1/companies/3/tally-education/')
  expect(api.post.mock.calls[0][1]).toMatchObject({ action: 'preview', bill: {
    kind: 'Purchase', number: 'DEMO-P-1', party: 'QA Supplier', total: '1180.00',
  } })
  cleanup()
})

it('uses scanned HSN and unit, detects a purchase invoice, and has no discount control', async () => {
  api.post.mockResolvedValueOnce({ data: {
    kind: 'Purchase', supplier: 'Madhav Enterprises', customer: 'CMHP PRIVATE LIMITED',
    number: '00374', date: '2026-12-18', gstin: '27RSTPS2055H1ZR', total: '7670',
    tax: 'IGST', round_off: '0', text: 'IGST 18%', warnings: [],
    items: [{ name: 'TIJ 25mm solvent ink cartridge', hsn: '8443', qty: '2', unit: 'PCS', rate: '3250', gst: '18' }],
  } })
  api.post.mockResolvedValueOnce({ data: { id: 41, version: 1, token: 'preview-token', bill: {
    company: 'CMHP PHARMA TEST', kind: 'Purchase', reference: '00374', date: '2026-12-18',
    party: 'Madhav Enterprises', total: '7670.00', entries: [
      { role: 'party', ledger: 'Madhav Enterprises', amount: '7670.00' },
      { role: 'purchase', ledger: 'QA Purchase', amount: '-6500.00' },
      { role: 'input_igst', ledger: 'QA Input IGST', amount: '-1170.00' },
    ],
  } } })
  render(<TallyDemo companyId={3} admin />)
  click('Tally Educational Demo')
  click('Sales')
  click('Manual entry / Scan bill')
  const file = new File(['dummy invoice'], 'invoice.pdf', { type: 'application/pdf' })
  fireEvent.change(screen.getByLabelText('Upload bill'), { target: { files: [file] } })

  expect(await screen.findByDisplayValue('Madhav Enterprises')).toBeTruthy()
  expect(screen.getByLabelText('HSN/SAC line 1').value).toBe('8443')
  expect(screen.getByLabelText('unit line 1').value).toBe('PCS')
  expect(screen.queryByLabelText('disc line 1')).toBeNull()
  const itemRow = document.querySelector('.td-item-table tbody tr')
  expect(itemRow.textContent).toContain('₹1,170.00')
  expect(itemRow.textContent).toContain('₹7,670.00')
  expect(screen.getByLabelText('Supplier ledger')).toBeTruthy()
  expect(screen.queryByLabelText('Customer ledger')).toBeNull()
  fireEvent.change(screen.getByLabelText('Bill type for CMHP'), { target: { value: 'Sales' } })
  expect(screen.getByLabelText('Customer ledger')).toBeTruthy()
  expect(screen.getByLabelText('Customer ledger').value).toBe('CMHP PRIVATE LIMITED')
  fireEvent.change(screen.getByLabelText('Bill type for CMHP'), { target: { value: 'Purchase' } })
  expect(screen.getByLabelText('Supplier ledger')).toBeTruthy()

  fireEvent.click(screen.getByLabelText(/I checked the party/))
  click('Add voucher to Day Book')
  click('Day Book (1)')
  click('Push to Tally')
  await waitFor(() => expect(api.post).toHaveBeenCalledTimes(2))
  expect(api.post.mock.calls[1][1].bill.items[0]).toMatchObject({ hsn: '8443', unit: 'PCS' })
  expect(api.post.mock.calls[1][1].bill.items[0]).not.toHaveProperty('disc')
})

it('imports bank CSV rows for review only, then lets the user select them', async () => {
  api.post.mockResolvedValueOnce({ data: { rows: [
    { date: '2026-04-01', description: 'NEFT QA Supplier', reference: 'BANK-1', amount: '-125.00' },
    { date: '2026-04-02', description: 'Bank charges', reference: 'BANK-2', amount: '-25.00' },
  ] } })
  render(<TallyDemo companyId={3} admin />)
  click('Tally Educational Demo')
  click('Bank')
  click('Import statement / Manual bank entry')
  const file = new File([
    'Date,Description,Reference,Debit,Credit\n01/04/2026,NEFT QA Supplier,BANK-1,125.00,\n02/04/2026,Bank charges,BANK-2,25.00,',
  ], 'statement.csv', { type: 'text/csv' })
  fireEvent.change(screen.getByLabelText('Upload statement'), { target: { files: [file] } })
  await screen.findByText(/2 rows found/)
  expect(api.post.mock.calls[0][1]).toBeInstanceOf(FormData)
  expect(api.post.mock.calls[0][1].get('action')).toBe('statement')
  expect(screen.getByLabelText('party row 1').value).toBe('QA Supplier')
  fireEvent.click(screen.getByLabelText('Select row 1'))
  expect(screen.getByRole('button', { name: /Add selected to Day Book \(1\)/ }).disabled).toBe(false)
  expect(api.post).toHaveBeenCalledTimes(1)
})
