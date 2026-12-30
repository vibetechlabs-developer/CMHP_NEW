import { render, screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import api from '../../api/axios'
import SavedRecordDocument from './SavedRecordDocument'

vi.mock('../../api/axios', () => ({ default: { get: vi.fn() } }))

it('loads the selected saved variant for the canonical order and company', async () => {
  api.get.mockResolvedValue({
    data: { found: true, data: { batch_no: 'HML26-001', result: 'Saved QC observation' } },
  })
  render(<SavedRecordDocument
    isOpen
    onClose={() => {}}
    order={{ company_id: 2, order_id: 'legacy-301', sales_order_id: 45, order_number: 'SO-45' }}
    docType="ATTACHMENT_2"
    subType="before_filter"
    title="Test Request"
  />)
  expect(await screen.findByText('Saved QC observation')).toBeTruthy()
  expect(api.get).toHaveBeenCalledWith('/v1/companies/2/orders/45/documents/ATTACHMENT_2/', expect.objectContaining({
    params: { sub_type: 'before_filter' },
  }))
})
