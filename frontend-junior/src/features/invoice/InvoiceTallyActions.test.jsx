import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import InvoiceTallyActions from './InvoiceTallyActions'
import api from '../../api/axios'

vi.mock('react-redux', () => ({ useSelector: () => 2 }))
vi.mock('../../api/axios', () => ({ default: { get: vi.fn() } }))

afterEach(cleanup)

it('opens directly on the working Sales Invoices scan section', async () => {
  api.get.mockImplementation(url => Promise.resolve({ data: url.endsWith('/live-tally/company/')
    ? { company: { Name: 'CMHP PRIVATE LIMITED' } }
    : { ready: true, enabled: true, company: 'CMHP PRIVATE LIMITED',
      message: 'Tally company verified.' } }))
  render(<InvoiceTallyActions companyId={2} admin />)
  fireEvent.click(screen.getByRole('button', { name: 'Live Tally' }))
  expect(await screen.findByText('Saved Sales Invoices')).toBeTruthy()
  await waitFor(() => expect(api.get).toHaveBeenCalledWith('/v1/companies/2/live-tally-sales/',
    expect.objectContaining({ timeout: 25000 })))
  await waitFor(() => expect(screen.getByRole('button', { name: 'Scan invoices' }).disabled).toBe(false))
  expect(screen.getByRole('button', { name: 'Scan invoices' }).disabled).toBe(false)
  expect(screen.getByRole('button', { name: 'Sales invoices' }).getAttribute('aria-pressed')).toBe('true')
})
