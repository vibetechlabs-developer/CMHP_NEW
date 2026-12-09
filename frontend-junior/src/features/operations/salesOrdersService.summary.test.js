import { beforeEach, expect, it, vi } from 'vitest'
import api from '../../api/axios'
import { getSalesOrderSummary } from './salesOrdersService'

vi.mock('../../api/axios', () => ({ default: { get: vi.fn() } }))
beforeEach(() => api.get.mockReset())

it('totals every live page when the server returns a paginated response', async () => {
  api.get
    .mockResolvedValueOnce({ data: { next: 'page-2', results: [
      { status: 'CONFIRMED', workflow_stage: 'PRODUCTION', currency: 'INR', subtotal: '123.45', requested_delivery_date: '2000-01-01' },
    ] } })
    .mockResolvedValueOnce({ data: { next: null, results: [
      { status: 'DRAFT', currency: 'INR', subtotal: '0.05' },
      { status: 'CONFIRMED', workflow_stage: 'DISPATCHED', currency: 'USD', subtotal: '75.00' },
    ] } })

  await expect(getSalesOrderSummary(2, { from: '2000-01-01' })).resolves.toEqual({
    total: 3, pending: 2, overdue: 1, order_value: 123.5, confirmed_value: 123.45,
  })
  expect(api.get).toHaveBeenLastCalledWith('/v1/companies/2/sales-orders/', {
    params: { page: 2, order_date_from: '2000-01-01' },
  })
})

it('rejects a response with missing summary fields', async () => {
  api.get.mockResolvedValueOnce({ data: { total: 5 } })
  await expect(getSalesOrderSummary(2)).rejects.toThrow('summary is unavailable')
})
