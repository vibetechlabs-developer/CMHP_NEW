import { lazy, Suspense } from 'react'
import {
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'

import ProtectedRoute, {
  PageRoute,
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

import LiveTally from '../features/live-tally/LiveTally'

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


const OrganizationSetupPage = lazy(() => import('../features/organizationSetup/OrganizationSetupPage'))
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
              <PageRoute pageKey="dashboard">
                <Suspense fallback={<p role="status">Loading dashboard…</p>}>
                  <Dashboard />
                </Suspense>
              </PageRoute>
            }
          />


          {/* =================================================
              USER MANAGEMENT
              ================================================= */}

          <Route
            path="/companies"
            element={
              <PageRoute pageKey="user_management">
                <Companies />
              </PageRoute>
            }
          />


          <Route
            path="/organization-setup"
            element={
              <Suspense fallback={<p role="status">Loading organization settings…</p>}>
                <OrganizationSetupPage />
              </Suspense>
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
              <PageRoute pageKey="products">
                <ProductsPage />
              </PageRoute>
            }
          />

          <Route
            path="/products/:companyId/:productId/formulas"
            element={
              <PageRoute pageKey="products">
                <FormulaWorkspacePage />
              </PageRoute>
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
            element={
              <PageRoute pageKey="orders">
                <Orders />
              </PageRoute>
            }
          />


          <Route
            path="/quality"
            element={
              <PageRoute pageKey="quality_assurance">
                <Quality />
              </PageRoute>
            }
          />

          {/* MATERIAL QC */}
          <Route
            path="/material-qc"
            element={
              <PageRoute pageKey="quality_control">
                <MaterialQC />
              </PageRoute>
            }
          />

          {/* QUALITY CONTROL / CERTIFICATE OF ANALYSIS */}
          <Route
            path="/qc"
            element={
              <PageRoute pageKey="quality_control">
                <QcList />
              </PageRoute>
            }
          />

          <Route
            path="/qc/view/:orderId"
            element={
              <PageRoute pageKey="quality_control">
                <QcViewPage />
              </PageRoute>
            }
          />


          {/* =================================================
              PRODUCTION & BMR
              ================================================= */}

          <Route
            path="/production"
            element={
              <PageRoute pageKey="production">
                <Production />
              </PageRoute>
            }
          />

          <Route
            path="/production/bmr"
            element={
              <PageRoute pageKey="production">
                <BmrForm />
              </PageRoute>
            }
          />

          <Route
            path="/production/bmr/:orderId"
            element={
              <PageRoute pageKey="production">
                <BmrForm />
              </PageRoute>
            }
          />

          {/* Records Route */}
          <Route
            path="/records"
            element={
              <PageRoute pageKey="records">
                <RecordsPage />
              </PageRoute>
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
              <PageRoute pageKey="dispatch">
                <DispatchPage />
              </PageRoute>
            }
          />

          <Route
            path="/production/invoice/:orderId"
            element={
              <PageRoute pageKey="invoices">
                <ProductionInvoice />
              </PageRoute>
            }
          />

          <Route
            path="/live-tally"
            element={<PageRoute pageKey="live_tally"><LiveTally /></PageRoute>}
          />

          <Route
            path="/invoices/new"
            element={
              <PageRoute pageKey="invoices">
                <InvoiceViewPage isNew />
              </PageRoute>
            }
          />

          <Route
            path="/invoices/view/:id"
            element={
              <PageRoute pageKey="invoices">
                <InvoiceViewPage />
              </PageRoute>
            }
          />

          <Route
            path="/invoices/:id"
            element={
              <PageRoute pageKey="invoices">
                <InvoiceViewPage />
              </PageRoute>
            }
          />

          <Route
            path="/invoices"
            element={
              <PageRoute pageKey="invoices">
                <Invoice />
              </PageRoute>
            }
          />




          {/* CUSTOMER MANAGEMENT */}

          <Route
            path="/customer-management"
            element={
              <PageRoute pageKey="customers">
                <CustomerManagement />
              </PageRoute>
            }
          />


          {/* =================================================
              HRMS
              ================================================= */}

          <Route
            path="/hrms"
            element={
              <PageRoute pageKey="hr_dashboard">
                <HrDashboard />
              </PageRoute>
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
              <PageRoute pageKey="employees">
                <Employees />
              </PageRoute>
            }
          />


          <Route
            path="/hrms/attendance"
            element={
              <PageRoute pageKey="attendance">
                <Attendance />
              </PageRoute>
            }
          />


          <Route
            path="/hrms/leave"
            element={
              <PageRoute pageKey="leave">
                <Leave />
              </PageRoute>
            }
          />


          <Route
            path="/hrms/holidays"
            element={
              <PageRoute pageKey="holidays_shifts">
                <Holidays />
              </PageRoute>
            }
          />


          <Route
            path="/hrms/shifts"
            element={
              <PageRoute pageKey="holidays_shifts">
                <Shifts />
              </PageRoute>
            }
          />


          <Route
            path="/hrms/designations"
            element={
              <PageRoute pageKey="designations">
                <Designations />
              </PageRoute>
            }
          />

          <Route
            path="/hrms/designation"
            element={
              <Navigate to="/hrms/designations" replace />
            }
          />


          {/* =================================================
              PAYROLL
              ================================================= */}

          <Route
            path="/hrms/payroll"
            element={
              <PageRoute pageKey="payroll">
                <Payroll
                  initialTab="structures"
                />
              </PageRoute>
            }
          />


          {/* =================================================
              EMPLOYEE MY SALARY
              ================================================= */}

          <Route
            path="/hrms/my-salary"
            element={
              <PageRoute pageKey="self_service">
                <MySalary />
              </PageRoute>
            }
          />


          {/* =================================================
              SALARY HISTORY
              ================================================= */}

          <Route
            path="/hrms/salary-history"
            element={
              <PageRoute pageKey="payroll">
                <Payroll
                  initialTab="history"
                />
              </PageRoute>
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
              <PageRoute pageKey="hr_reports_audit">
                <AuditLog />
              </PageRoute>
            }
          />


          {/* =================================================
              HR REPORTS
              ================================================= */}

          <Route
            path="/hrms/reports"
            element={
              <PageRoute pageKey="hr_reports_audit">
                <HrReports />
              </PageRoute>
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
