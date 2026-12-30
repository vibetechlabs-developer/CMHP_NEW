// @vitest-environment jsdom

import { configureStore } from '@reduxjs/toolkit'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { Provider } from 'react-redux'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, expect, it, vi } from 'vitest'

import { listCustomers } from '../operations/customersService'
import InvoiceViewPage from './InvoiceViewPage'
import { fillInvoiceCustomerGstin } from './invoiceGstin'

vi.mock('../operations/customersService', () => ({
  listCustomers: vi.fn(),
}))

vi.mock('../../components/DocumentScaleWrapper', () => ({
  default: ({ children }) => children,
}))

afterEach(cleanup)

const GSTIN = '27AAAAA0000A1Z5'

function renderInvoice(path, orders = [], invoices = []) {
  const erp = {
    activeCompanyId: 2,
    activeCompanyKey: 'cmhp',
    byCompany: { cmhp: { orders, invoices } },
    customers: [],
    products: [],
    batches: [],
    orderInvoices: {},
  }
  const store = configureStore({ reducer: { erp: (state = erp) => state } })
  render(
    <Provider store={store}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/invoices/:id" element={<InvoiceViewPage />} />
        </Routes>
      </MemoryRouter>
    </Provider>
  )
}

it('fills both GST fields when a saved customer company is selected for a new invoice', async () => {
  listCustomers.mockResolvedValue({
    results: [{ id: 7, name: 'Registered Buyer Ltd', code: 'REG', gst_number: GSTIN }],
  })
  renderInvoice('/invoices/new')
  const select = screen.getByLabelText('Customer company')
  fireEvent.focus(select)
  fireEvent.change(select, { target: { value: 'Registered' } })
  fireEvent.click(await screen.findByRole('button', { name: /Registered Buyer Ltd/ }))

  expect(listCustomers).toHaveBeenCalledWith(2, { search: 'Registered', pageSize: 25, isActive: true })
  expect(screen.getAllByDisplayValue(GSTIN)).toHaveLength(2)
})

it('uses the GST number from the linked order without a customer in the local store', () => {
  renderInvoice('/invoices/19', [
    { id: 19, customer_id: 7, customer_name: 'Registered Buyer Ltd', customer_gst_number: GSTIN },
  ])
  expect(screen.getAllByDisplayValue(GSTIN)).toHaveLength(2)
})

it('preserves a saved GST number and leaves a different buyer unfilled', () => {
  const sheet = {
    consignee_name: 'Registered Buyer Ltd',
    consignee_gstin: '24BBBBB0000B1Z5',
    buyer_name: 'Different Company Ltd',
    buyer_gstin: '',
  }
  expect(fillInvoiceCustomerGstin(sheet, GSTIN, 'Registered Buyer Ltd')).toBe(sheet)
})
