import { cleanup, render, screen, fireEvent, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import api from '../../api/axios'
import SalesOrdersPanel from './SalesOrdersPanel'
import BatchPlanningPage from '../inventory/tabs/BatchPlanningPage'
import { listSalesOrders, getSalesOrder as getDialogOrder } from './salesOrdersService'
import { getSalesOrder } from '../manufacturing/salesOrdersService'
import { allocateBatchNumber, createBatchPlan, listBatchPlans } from '../manufacturing/batchPlansService'

vi.mock('../../api/axios', () => ({
  default: {
    get: vi.fn(async () => ({ data: { results: [] } })),
    post: vi.fn(),
    patch: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}))
vi.mock('../../hooks/usePermissions', () => ({
  default: () => ({ realCompanyId: 7, hasPermission: () => true }),
}))
vi.mock('../../hooks/useAuth', () => ({ default: () => ({ user: { id: 1 } }) }))
vi.mock('../../hooks/useSelectedCompany', () => ({
  default: () => ({ companyId: 8, companiesReady: true, companies: [{ id: 7 }, { id: 8 }] }),
}))
vi.mock('../../hooks/useCompanyPermissions', () => ({
  default: () => ({ hasPermission: () => true }),
}))
vi.mock('./salesOrdersService', () => ({ listSalesOrders: vi.fn(), updateOrderStatus: vi.fn(), deleteSalesOrder: vi.fn(), deleteOrderErrorMessage: vi.fn(), getSalesOrder: vi.fn(), updateSalesOrder: vi.fn(), createSalesOrder: vi.fn(), confirmSalesOrder: vi.fn(), getConfirmationPreview: vi.fn() }))
vi.mock('./productTypesService', () => ({ listProductTypes: vi.fn(async () => []) }))
vi.mock('./batchPlansService', () => ({ listBatchPlansForOrder: vi.fn(async () => []) }))
vi.mock('../formulas/FormulasPage', () => ({ default: () => null }))
vi.mock('./ImportSalesOrdersModal', () => ({ default: () => null }))
vi.mock('../bmr/BmrPanel', () => ({ default: () => null }))
vi.mock('../formulas/RequirementCalculator', () => ({ default: () => null }))
vi.mock('../store/IssueOutwardModal', () => ({ default: () => null }))
vi.mock('../manufacturing/salesOrdersService', () => ({ getSalesOrder: vi.fn(), listSalesOrders: vi.fn(async () => ({ results: [] })) }))
vi.mock('../manufacturing/batchPlansService', () => ({
  allocateBatchNumber: vi.fn(), createBatchPlan: vi.fn(), getBatchPlan: vi.fn(),
  listBatchPlans: vi.fn(), listEligibleRevisionsForProduct: vi.fn(), listPlanningUnits: vi.fn(),
}))

afterEach(() => { cleanup(); vi.clearAllMocks() })

const href = '/inventory/batch-planning?company=7&order=42'
const order = { id: 42, company_id: 7, reference: 'SO-42', status: 'CONFIRMED', lines: [
  { id: 51, line_number: 1, product_code: 'P-1', product_name: 'Test product', quantity: '10', sales_uom_code: 'BOX' },
] }

function renderRoute(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/orders" element={<SalesOrdersPanel />} />
        <Route path="/inventory/batch-planning" element={<BatchPlanningPage />} />
      </Routes>
    </MemoryRouter>,
  )
}

it('hands off the active Orders row using its persisted company and order', async () => {
  listSalesOrders.mockResolvedValue({ count: 1, results: [order] })
  getSalesOrder.mockResolvedValue(order)
  renderRoute('/orders')
  const link = await screen.findByRole('link', { name: 'Plan Production' })
  expect(link.getAttribute('href')).toBe(href)
  fireEvent.click(link)
  await screen.findByRole('option', { name: /Test product/ })
  expect(getSalesOrder).toHaveBeenCalledWith(7, '42')
  expect(createBatchPlan).not.toHaveBeenCalled()
  expect(allocateBatchNumber).not.toHaveBeenCalled()
  expect(api.post).not.toHaveBeenCalled()
  expect(api.patch).not.toHaveBeenCalled()
  expect(api.put).not.toHaveBeenCalled()
  expect(api.delete).not.toHaveBeenCalled()
})

it('recovers URL context on a fresh mount and lists saved plans only after line selection', async () => {
  getSalesOrder.mockResolvedValue(order)
  listBatchPlans.mockResolvedValue({ results: [{ id: 1 }, { id: 2 }] })
  renderRoute(href)
  await screen.findByRole('option', { name: /Test product/ })
  expect(screen.getByLabelText('Sales order').value).toBe('42')
  expect(listBatchPlans).not.toHaveBeenCalled()
  fireEvent.change(screen.getByLabelText('Order line'), { target: { value: '51' } })
  await screen.findByRole('button', { name: 'Resume plan #1' })
  expect(screen.getByRole('button', { name: 'Resume plan #2' })).toBeTruthy()
  expect(createBatchPlan).not.toHaveBeenCalled()
})

it('opens the same read-only planner from the loaded order detail dialog', async () => {
  listSalesOrders.mockResolvedValue({ count: 1, results: [order] })
  getDialogOrder.mockResolvedValue(order)
  getSalesOrder.mockResolvedValue(order)
  renderRoute('/orders')
  fireEvent.click(await screen.findByRole('button', { name: 'View' }))
  const dialog = await screen.findByRole('dialog')
  const action = await within(dialog).findByRole('button', { name: 'Plan Production' })
  expect(getDialogOrder).toHaveBeenCalledWith(7, 42)
  fireEvent.click(action)
  await screen.findByRole('option', { name: /Test product/ })
  expect(getSalesOrder).toHaveBeenCalledWith(7, '42')
  expect(createBatchPlan).not.toHaveBeenCalled()
  expect(allocateBatchNumber).not.toHaveBeenCalled()
})
