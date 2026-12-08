import { lazy, Suspense } from 'react'
import {
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'

import ProtectedRoute, {
  RoleRoute,
} from './ProtectedRoute'

import PublicRoute
  from './PublicRoute'

import MainLayout
  from '../Layouts/MainLayout'

import Login
  from '../features/auth/Login'

import Companies
  from '../features/companies/Companies'

import ProductsPage
  from '../features/inventory/tabs/ProductsPage'

import FormulaWorkspacePage
  from '../features/inventory/tabs/FormulaWorkspacePage'

import Operations
  from '../features/operations/Operations'

import CustomerManagement
  from '../features/operations/CustomerManagement'

import Orders
  from '../features/operations/Orders'

import Quality
  from '../features/quality/Quality'

import MaterialQC
  from '../features/quality/MaterialQC'

import QcList
  from '../features/qc/QcList'

import QcViewPage
  from '../features/qc/QcViewPage'

import Production
  from '../features/production/Production'

import ProductionInvoice
  from '../features/production/ProductionInvoice'

import BmrForm
  from '../features/production/BmrForm'

import RecordsPage
  from '../features/records/RecordsPage'

import DispatchPage
  from '../features/dispatch/DispatchPage'

import InvoiceViewPage
  from '../features/invoice/InvoiceViewPage'

import Invoice
  from '../features/invoice/Invoice'


import WorkspaceSelection
  from '../features/workspace/WorkspaceSelection'

import HrDashboard
  from '../features/hrms/HrDashboard'

import Employees
  from '../features/hrms/Employees'

import Attendance
  from '../features/hrms/Attendance'

import Leave
  from '../features/hrms/Leave'

import Holidays
  from '../features/hrms/Holidays'

import Shifts
  from '../features/hrms/Shifts'

import Designations
  from '../features/hrms/Designations'

import Payroll
  from '../features/hrms/Payroll'

import HrReports
  from '../features/hrms/HrReports'

import MySalary
  from '../features/hrms/MySalary'

import AuditLog
  from '../features/hrms/AuditLog'

import Profile
  from '../features/profile/Profile'

import NotFound
  from '../components/NotFound'


const Dashboard = lazy(() => import('../features/dashboard/Dashboard'))
const Inventory = lazy(() => import('../features/inventory/Inventory'))

export default function AppRoutes() {

  return (

    <Routes>

      {/* =====================================================
          ROOT
          ===================================================== */}

      <Route
        path="/"
        element={
          <Navigate
            to="/dashboard"
            replace
          />
        }
      />


      {/* =====================================================
          PUBLIC
          ===================================================== */}

      <Route
        element={
          <PublicRoute />
        }
      >

        <Route
          path="/login"
          element={
            <Login />
          }
        />

      </Route>


      {/* =====================================================
          PROTECTED
          ===================================================== */}

      <Route
        element={
          <ProtectedRoute />
        }
      >

        {/* WORKSPACE SELECTION */}

        <Route
          path="/workspace-select"
          element={
            <WorkspaceSelection />
          }
        />


        {/* ===================================================
            MAIN APPLICATION LAYOUT
            =================================================== */}

        <Route
          element={
            <MainLayout />
          }
        >

          {/* =================================================
              PROFILE
              ================================================= */}

          <Route
            path="/profile"
            element={
              <Profile />
            }
          />


          {/* =================================================
              DASHBOARD
              ================================================= */}

          <Route
            path="/dashboard"
            element={
              <Suspense fallback={<p role="status">Loading dashboard…</p>}>
                <Dashboard />
              </Suspense>
            }
          />


          {/* =================================================
              USER MANAGEMENT
              ================================================= */}

          <Route
            path="/companies"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'HR_ADMINISTRATOR',
                  'HR_MANAGER',
                ]}
              >
                <Companies />
              </RoleRoute>
            }
          />


          {/* =================================================
              INVENTORY
              ================================================= */}

          <Route
            path="/inventory/*"
            element={
              <Suspense fallback={<p role="status">Loading inventory…</p>}>
                <Inventory />
              </Suspense>
            }
          />


          {/* =================================================
              PRODUCTS
              ================================================= */}

          <Route
            path="/products"
            element={
              <ProductsPage />
            }
          />

          <Route
            path="/products/:companyId/:productId/formulas"
            element={
              <FormulaWorkspacePage />
            }
          />

          <Route
            path="/operations"
            element={
              <Navigate to="/products" replace />
            }
          />


          <Route
            path="/orders"
            element={<Orders />}
          />


          <Route
            path="/quality"
            element={
              <Quality />
            }
          />

          {/* MATERIAL QC */}
          <Route
            path="/material-qc"
            element={
              <MaterialQC />
            }
          />

          {/* QUALITY CONTROL / CERTIFICATE OF ANALYSIS */}
          <Route
            path="/qc"
            element={
              <QcList />
            }
          />

          <Route
            path="/qc/view/:orderId"
            element={
              <QcViewPage />
            }
          />


          {/* =================================================
              PRODUCTION & BMR
              ================================================= */}

          <Route
            path="/production"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'DEPARTMENT_MANAGER',
                  'STORES_MANAGER',
                  'HR_MANAGER',
                  'EMPLOYEE',
                ]}
              >
                <Production />
              </RoleRoute>
            }
          />

          <Route
            path="/production/bmr"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'DEPARTMENT_MANAGER',
                  'STORES_MANAGER',
                  'HR_MANAGER',
                  'EMPLOYEE',
                ]}
              >
                <BmrForm />
              </RoleRoute>
            }
          />

          <Route
            path="/production/bmr/:orderId"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'DEPARTMENT_MANAGER',
                  'STORES_MANAGER',
                  'HR_MANAGER',
                  'EMPLOYEE',
                ]}
              >
                <BmrForm />
              </RoleRoute>
            }
          />

          {/* Records Route */}
          <Route
            path="/records"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'DEPARTMENT_MANAGER',
                  'STORES_MANAGER',
                  'HR_MANAGER',
                  'EMPLOYEE',
                ]}
              >
                <RecordsPage />
              </RoleRoute>
            }
          />

          {/* Redirect /bmr-records to /records */}
          <Route
            path="/bmr-records"
            element={<Navigate to="/records" replace />}
          />

          {/* Dispatch Route */}
          <Route
            path="/dispatch"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'DEPARTMENT_MANAGER',
                  'STORES_MANAGER',
                  'HR_MANAGER',
                  'EMPLOYEE',
                ]}
              >
                <DispatchPage />
              </RoleRoute>
            }
          />

          <Route
            path="/production/invoice/:orderId"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'DEPARTMENT_MANAGER',
                  'STORES_MANAGER',
                  'HR_MANAGER',
                  'EMPLOYEE',
                ]}
              >
                <ProductionInvoice />
              </RoleRoute>
            }
          />

          <Route
            path="/invoices/new"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'DEPARTMENT_MANAGER',
                  'STORES_MANAGER',
                  'HR_MANAGER',
                  'EMPLOYEE',
                ]}
              >
                <InvoiceViewPage isNew />
              </RoleRoute>
            }
          />

          <Route
            path="/invoices/view/:id"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'DEPARTMENT_MANAGER',
                  'STORES_MANAGER',
                  'HR_MANAGER',
                  'EMPLOYEE',
                ]}
              >
                <InvoiceViewPage />
              </RoleRoute>
            }
          />

          <Route
            path="/invoices/:id"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'DEPARTMENT_MANAGER',
                  'STORES_MANAGER',
                  'HR_MANAGER',
                  'EMPLOYEE',
                ]}
              >
                <InvoiceViewPage />
              </RoleRoute>
            }
          />

          <Route
            path="/invoices"
            element={
              <Invoice />
            }
          />




          {/* CUSTOMER MANAGEMENT */}

          <Route
            path="/customer-management"
            element={<CustomerManagement />}
          />


          {/* =================================================
              HRMS
              ================================================= */}

          <Route
            path="/hrms"
            element={
              <HrDashboard />
            }
          />

          <Route
            path="/hrms/dashboard"
            element={
              <Navigate to="/hrms" replace />
            }
          />


          <Route
            path="/hrms/employees"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'HR_ADMINISTRATOR',
                  'HR_MANAGER',
                ]}
              >
                <Employees />
              </RoleRoute>
            }
          />


          <Route
            path="/hrms/attendance"
            element={
              <Attendance />
            }
          />


          <Route
            path="/hrms/leave"
            element={
              <Leave />
            }
          />


          <Route
            path="/hrms/holidays"
            element={
              <Holidays />
            }
          />


          <Route
            path="/hrms/shifts"
            element={
              <Shifts />
            }
          />


          <Route
            path="/hrms/designations"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'HR_ADMINISTRATOR',
                  'HR_MANAGER',
                ]}
              >
                <Designations />
              </RoleRoute>
            }
          />

          <Route
            path="/hrms/designation"
            element={
              <Navigate to="/hrms/designations" replace />
            }
          />


          {/* =================================================
              PAYROLL (Admin management or Employee own salary)
              ================================================= */}

          <Route
            path="/hrms/payroll"
            element={
              <Payroll
                initialTab="structures"
              />
            }
          />


          {/* =================================================
              EMPLOYEE MY SALARY
              ================================================= */}

          <Route
            path="/hrms/my-salary"
            element={
              <RoleRoute
                nonAdminOnly
              >
                <MySalary />
              </RoleRoute>
            }
          />


          {/* =================================================
              SALARY HISTORY
              ================================================= */}

          <Route
            path="/hrms/salary-history"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'HR_ADMINISTRATOR',
                ]}
              >
                <Payroll
                  initialTab="history"
                />
              </RoleRoute>
            }
          />


          {/* =================================================
              AUDIT LOGS

              IMPORTANT:
              This must use AuditLog.jsx.

              Do NOT use:
              <Payroll initialTab="audit" />
              ================================================= */}

          <Route
            path="/hrms/audit-log"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'HR_ADMINISTRATOR',
                  'HR_MANAGER',
                ]}
              >
                <AuditLog />
              </RoleRoute>
            }
          />


          {/* =================================================
              HR REPORTS
              ================================================= */}

          <Route
            path="/hrms/reports"
            element={
              <RoleRoute
                roles={[
                  'SUPER_ADMIN',
                  'MANAGEMENT',
                  'HR_ADMINISTRATOR',
                  'HR_MANAGER',
                ]}
              >
                <HrReports />
              </RoleRoute>
            }
          />

        </Route>

      </Route>


      {/* =====================================================
          FALLBACK
          ===================================================== */}

      <Route
        path="*"
        element={
          <NotFound />
        }
      />

    </Routes>

  )

}
