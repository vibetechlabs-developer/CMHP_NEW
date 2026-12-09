import { expect, it } from 'vitest'
import { gateDispatchProgress } from './dispatchProgress'

it('keeps later stages pending when an older response includes progress on an unconfirmed order', () => {
  const order = {
    stages: [
      { key: 'order_created', status: 'yellow' },
      { key: 'qa', status: 'yellow' },
      { key: 'production', status: 'green' },
    ],
    done_count: 1,
    can_confirm_dispatch: true,
  }

  const gated = gateDispatchProgress(order)

  expect(gated.stages.map(({ status }) => status)).toEqual(['yellow', 'white', 'white'])
  expect(gated.done_count).toBe(0)
  expect(gated.can_confirm_dispatch).toBe(false)
  expect(order.stages[2].status).toBe('green')
})

it('uses the backend stages and dispatch eligibility after confirmation', () => {
  const order = {
    stages: [
      { key: 'order_created', status: 'green' },
      { key: 'invoice', status: 'white' },
    ],
    done_count: 1,
    can_confirm_dispatch: false,
  }
  expect(gateDispatchProgress(order)).toBe(order)
})
