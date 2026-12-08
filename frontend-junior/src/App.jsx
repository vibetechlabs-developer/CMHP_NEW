import {
  BrowserRouter,
} from 'react-router-dom'

import {
  AuthProvider,
} from './context/AuthProvider'

import {
  PageAccessProvider,
} from './context/PageAccessContext'

import {
  WorkspaceProvider,
} from './context/WorkspaceContext'

import AppRoutes
  from './routes/AppRoutes'

import ConfirmProvider from './components/ConfirmProvider'
import ErrorBoundary
  from './components/ErrorBoundary'

import ToastContainer
  from './components/ToastContainer'


import './cmhp-reference.css'


export default function App() {

  return (

    <BrowserRouter>

      <ErrorBoundary>

        <ConfirmProvider>

          <AuthProvider>

            <PageAccessProvider>

              <WorkspaceProvider>

                <AppRoutes />

                <ToastContainer />


              </WorkspaceProvider>

            </PageAccessProvider>

          </AuthProvider>

        </ConfirmProvider>

      </ErrorBoundary>

    </BrowserRouter>

  )

}