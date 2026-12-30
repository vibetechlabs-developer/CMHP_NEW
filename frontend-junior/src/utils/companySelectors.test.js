import {expect, it} from 'vitest'
import {selectActiveCompanyId, toCompanyId} from './companySelectors'

it('keeps the selected database company ID and supports the two legacy aliases', () => {
  for (const id of [1, 2, 3, 47]) {
    expect(selectActiveCompanyId({erp:{activeCompanyId:String(id)}})).toBe(id)
  }
  expect(toCompanyId('cmhp')).toBe(2)
  expect(toCompanyId('tej')).toBe(3)
})
