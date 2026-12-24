import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import TallyDemo from './TallyDemo'
import api from '../../api/axios'

vi.mock('../../api/axios', () => ({ default: { get: vi.fn(), post: vi.fn() } }))
afterEach(cleanup)
const click = name => fireEvent.click(screen.getByRole('button', { name }))

it('shows only the local English demo and clears the session on close', () => {
  render(<TallyDemo />)
  click('Tally Educational Demo')
  expect(screen.getByText('Purchase · As Voucher')).toBeTruthy()
  expect(screen.queryByText('Check connection')).toBeNull()
  for (const tab of ['Purchase', 'Sales', 'Bank']) {
    click(tab)
    const select = screen.getByLabelText('Sample voucher')
    for (const option of Array.from(select.options)) {
      fireEvent.change(select, { target: { value: option.value } })
      click('Add to demo Day Book')
      expect(screen.getByText('Added to Day Book').disabled).toBe(true)
    }
  }
  click('Day Book (8)')
  expect(document.querySelectorAll('details')).toHaveLength(8)
  click('Ledger balances')
  expect(screen.getByText('QA Bank')).toBeTruthy()
  expect(screen.getByText('QA Round Off')).toBeTruthy()
  click('Close demo')
  click('Tally Educational Demo')
  expect(screen.getByText('Day Book (0)')).toBeTruthy()
  expect(api.get).not.toHaveBeenCalled()
  expect(api.post).not.toHaveBeenCalled()
})

it('nets payment against purchase and requires confirmation before resetting', () => {
  render(<TallyDemo />)
  click('Tally Educational Demo')
  click('Add to demo Day Book')
  click('Bank')
  fireEvent.change(screen.getByLabelText('Sample voucher'), { target: { value: 'PAYMENT' } })
  click('Add to demo Day Book')
  click('Ledger balances')
  expect(screen.getByText('QA Supplier').closest('tr').textContent).toBe('QA Supplier——')
  click('Day Book (2)')
  click('Reset demo')
  click('Cancel')
  expect(document.querySelectorAll('details')).toHaveLength(2)
  click('Reset demo')
  click('Confirm reset')
  expect(screen.getByText('Day Book (0)')).toBeTruthy()
})
