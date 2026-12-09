import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemoryRouter } from 'react-router-dom'
import ControlSampleRegisterTab from './ControlSampleRegisterTab'
import { controlSamplesService } from '../controlSamplesService'

vi.mock('../../../hooks/useSelectedCompany', () => ({
  default: () => ({ companies: [{ id: 2, name: 'CMHP' }], companiesReady: true, companyId: 2 }),
}))

vi.mock('../../../hooks/usePageAccess', () => ({
  usePageAccess: () => ({ canEdit: (page) => page === 'control_samples' }),
}))

vi.mock('../controlSamplesService', () => ({
  controlSamplesService: {
    listPendingBatches: vi.fn(), listSamplePage: vi.fn(), logSample: vi.fn(),
    disposeSample: vi.fn(), updateSample: vi.fn(),
  },
}))

afterEach(() => {
  cleanup()
  vi.resetAllMocks()
})

it('logs the actual sample data and discards an expired retention sample with the entered remarks', async () => {
  const sample = { id: 9, batchNo: 'AH2602', productName: 'Sample product', sampleQty: 3, unit: 'strips', status: 'DUE_DISPOSAL' }
  const page = (results) => ({ results, count: results.length, hasNext: false })
  controlSamplesService.listPendingBatches.mockResolvedValue(page([
    { id: 17, batchNo: sample.batchNo, productName: sample.productName, productCode: 'P-1', packSize: '1 strip' },
  ]))
  controlSamplesService.listSamplePage.mockResolvedValue(page([sample]))
  controlSamplesService.logSample.mockResolvedValue(sample)
  controlSamplesService.disposeSample.mockImplementation(async () => {
    controlSamplesService.listSamplePage.mockResolvedValue(page([{ ...sample, status: 'DISPOSED' }]))
  })

  render(<MemoryRouter><ControlSampleRegisterTab /></MemoryRouter>)
  fireEvent.click(await screen.findByRole('button', { name: 'Record sample' }))
  expect(screen.getByRole('heading', { name: `Record sample for ${sample.batchNo}` })).toBeTruthy()
  expect(document.activeElement).toBe(screen.getByLabelText(/^Retained quantity/))
  for (const [label, value] of [
    ['Retained quantity', '3'], ['Unit', sample.unit], ['Storage location', 'Rack A, shelf 2'],
    ['Product expiry date', '2026-12-01'],
  ]) {
    fireEvent.change(screen.getByLabelText(new RegExp('^' + label)), { target: { value } })
  }
  fireEvent.click(screen.getByRole('button', { name: 'Save sample' }))
  expect(await screen.findByText('3 strips')).toBeTruthy()
  expect(controlSamplesService.logSample).toHaveBeenCalledWith(expect.objectContaining({
    companyId: 2, batchPlanId: 17, sampleQty: '3', unit: 'strips', expDate: '2026-12-01', sampleType: 'RETENTION', storageLocation: 'Rack A, shelf 2',
  }))

  expect(controlSamplesService.listSamplePage).toHaveBeenCalledWith(
    expect.objectContaining({ companyId: 2, sampleType: 'RETENTION' }),
  )
  fireEvent.click(screen.getByRole('button', { name: 'Discard' }))
  const confirm = screen.getByRole('button', { name: 'Confirm discard' })
  expect(confirm.disabled).toBe(true)
  fireEvent.change(screen.getByLabelText(/Disposal remarks/), { target: { value: 'Documented in disposal register.' } })
  fireEvent.click(confirm)
  expect(await screen.findByText('Discarded')).toBeTruthy()
  expect(screen.queryByRole('button', { name: 'Discard' })).toBeNull()
  expect(controlSamplesService.disposeSample).toHaveBeenCalledWith(9, { companyId: 2, remarks: 'Documented in disposal register.' })
})

it('allows editing active retention samples and hides the discard action', async () => {
  const sample = { id: 9, batchNo: 'HML26-001', productName: 'CURE RENOL', sampleQty: 10, unit: 'bottles', storageLocation: 'Rack A', status: 'ACTIVE' }
  controlSamplesService.listPendingBatches.mockResolvedValue({ results: [], count: 0, hasNext: false })
  controlSamplesService.listSamplePage
    .mockResolvedValueOnce({ results: [sample], count: 1, hasNext: false })
    .mockResolvedValueOnce({ results: [{ ...sample, sampleQty: 11 }], count: 1, hasNext: false })
  controlSamplesService.updateSample.mockResolvedValue(undefined)

  render(<MemoryRouter><ControlSampleRegisterTab /></MemoryRouter>)
  fireEvent.click(screen.getByRole('button', { name: 'Saved samples' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Edit' }))
  expect(screen.getByText('Batch HML26-001 · CURE RENOL')).toBeTruthy()
  fireEvent.change(screen.getByLabelText(/^Retained quantity/), { target: { value: '11' } })
  fireEvent.click(screen.getByRole('button', { name: 'Save changes' }))
  expect(await screen.findByText('11 bottles')).toBeTruthy()
  expect(controlSamplesService.updateSample).toHaveBeenCalledWith(9, expect.objectContaining({ sampleQty: '11', companyId: 2 }))

  expect(screen.queryByRole('button', { name: 'Discard' })).toBeNull()
  expect(screen.queryByRole('button', { name: 'Delete' })).toBeNull()
})
