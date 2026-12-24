import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import InvoiceTallyActions from './InvoiceTallyActions'

vi.mock('../live-tally/LiveTally', () => ({ LiveTallyWorkspace: ({ companyId, admin, modal }) =>
  <div>Live workspace {companyId} {admin && modal ? 'admin' : 'operator'}</div> }))

afterEach(cleanup)

it('opens the single live workspace for the active invoice company', () => {
  render(<InvoiceTallyActions companyId={2} admin />)
  fireEvent.click(screen.getByRole('button', { name: 'Live Tally' }))
  expect(screen.getByText('Live workspace 2 admin')).toBeTruthy()
  expect(screen.queryByText(/Educational Demo/)).toBeNull()
})
