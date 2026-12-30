import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import api from '../../api/axios'
import { InvoiceManagement } from './InvoiceManagement'

vi.mock('../../api/axios', () => ({ default: { get: vi.fn(), delete: vi.fn(), patch: vi.fn(), post: vi.fn() } }))
afterEach(() => { cleanup(); vi.resetAllMocks() })

it('requires a reason and confirmation before deleting', async () => {
  api.get.mockResolvedValue({ data: { version: 3, editable: true } })
  api.delete.mockResolvedValue({})
  const changed = vi.fn()
  render(<InvoiceManagement companyId={2} documentId={4} mode="delete" close={vi.fn()} changed={changed} />)
  const submit = await screen.findByRole('button', { name: 'Delete invoice' })
  expect(submit.disabled).toBe(true)
  fireEvent.change(screen.getByLabelText('Reason'), { target: { value: 'Duplicate invoice' } })
  expect(submit.disabled).toBe(true)
  fireEvent.click(screen.getByLabelText('Confirm this action'))
  fireEvent.click(submit)
  await waitFor(() => expect(api.delete).toHaveBeenCalledWith(
    '/v1/companies/2/invoice-management/4/', { data: { version: 3, reason: 'Duplicate invoice' } }))
  expect(changed).toHaveBeenCalled()
})

it('keeps a posted invoice locked for editing', async () => {
  api.get.mockResolvedValue({ data: { version: 3, editable: false } })
  render(<InvoiceManagement companyId={2} documentId={4} mode="edit" close={vi.fn()} changed={vi.fn()} />)
  expect(await screen.findByRole('alert')).toBeTruthy()
  expect(screen.getByRole('button', { name: 'Edit invoice' }).disabled).toBe(true)
  expect(api.patch).not.toHaveBeenCalled()
})
