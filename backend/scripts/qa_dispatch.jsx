import React from 'react'
import {createRoot} from 'react-dom/client'
import {Provider} from 'react-redux'
import {configureStore} from '@reduxjs/toolkit'
import {MemoryRouter} from 'react-router-dom'
import {AuthContext} from './src/context/AuthContext'
import {PageAccessProvider} from './src/context/PageAccessContext'
import {storage} from './src/utils/storage'
import DispatchPage from './src/features/dispatch/DispatchPage'

export async function exerciseDispatch(token, companyId) {
  storage.setToken(token)
  const store = configureStore({reducer: {erp: (state = {activeCompanyId: companyId}) => state}})
  const container = document.createElement('div')
  document.body.append(container)
  const root = createRoot(container)
  const auth = { token, isAuthenticated: true }
  root.render(
    <MemoryRouter>
      <Provider store={store}>
        <AuthContext.Provider value={auth}>
          <PageAccessProvider><DispatchPage /></PageAccessProvider>
        </AuthContext.Provider>
      </Provider>
    </MemoryRouter>
  )
  function whenRendered(selector) {
    return new Promise(resolve => {
      const check = () => {
        const target = container.querySelector(selector)
        if (target) {
          observer.disconnect()
          resolve(target)
        }
      }
      const observer = new MutationObserver(check)
      observer.observe(container, {subtree: true, childList: true, attributes: true})
      check()
    })
  }
  const button = await whenRendered('.disp-confirm-btn.enabled:not(:disabled)')
  button.click()
  const confirm = await whenRendered('.disp-modal-confirm-btn:not(:disabled)')
  confirm.click()
  await whenRendered('.disp-toast.success')
  root.unmount()
}
