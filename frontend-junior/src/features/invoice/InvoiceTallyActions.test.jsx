import { render, screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import InvoiceTallyActions from './InvoiceTallyActions'

vi.mock('./TallySales', () => ({ default: ({ companyId, admin }) =>
  <div>Tally Sales {companyId} {admin ? 'admin' : 'operator'}</div> }))
vi.mock('./TallyDemo', () => ({ default: ({ companyId }) => <div>Educational Demo {companyId}</div> }))

it('mounts separate sales and demo actions for the active invoice company', () => {
  render(<InvoiceTallyActions companyId={2} admin />)
  expect(screen.getByText('Tally Sales 2 admin')).toBeTruthy()
  expect(screen.getByText('Educational Demo 2')).toBeTruthy()
})
