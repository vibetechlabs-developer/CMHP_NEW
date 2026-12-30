# CMHP Pharmaceutical ERP - Responsive Checklist & Audit

## 1. Shell & Global Foundation
- [x] Meta viewport verified in `index.html` (scalable, no user-scalable=no)
- [x] Mobile-first / scoped media query architecture (<=480, <=768, <=1024, desktop >=1025 untouched)
- [x] App Shell Sidebar: On <=1024px, collapses to off-canvas drawer with smooth slide-in
- [x] Hamburger toggle button in sticky top header (<=1024px)
- [x] Dark backdrop overlay when drawer is open (click to close)
- [x] Body scroll lock while sidebar drawer is open
- [x] Close sidebar automatically on navigation item click
- [x] Sidebar bottom card ("Better Health / Brighter Tomorrow") fully reachable on mobile
- [x] Typography & Touch: form inputs/selects/textareas at least 16px to prevent iOS auto-zoom
- [x] Buttons and touch targets at least 40-44px high with proper tap clearance
- [x] Full viewport height using 100dvh (safe for mobile URL bars)
- [x] Safe-area-inset padding on sticky bars
- [x] Elimination of horizontal scroll: min-width: 0 on flex children, overflow-wrap: anywhere, no fixed container widths

## 2. Authentication & Shell Modals
- [x] Login screen (`/login`): responsive pharma card, clean inputs, no overflow at 320px
- [x] Workspace Selection (`/workspace-select`): stacked grid on mobile, easy tap
- [x] User Profile (`/profile`): responsive form sections, proper stacking
- [x] Notification Center & Workspace Switcher: responsive popover / full-width dropdown
- [x] Modal dialogs: full-width / bottom-sheet on mobile, internal scroll, sticky action bar, visible close button
- [x] Toast container: viewport-bounded, no horizontal overflow

## 3. Dashboard (`/dashboard`)
- [x] Pharma hero banner: scales cleanly without covering text or clipping
- [x] Key metrics & Stat cards: reflows from 4-col to 2-col (tablet) and 1-col (mobile)
- [x] Production & QC progress charts: responsive container width, legends wrap cleanly
- [x] Activity feeds & tables: responsive cards / scrollable containers

## 4. Products & Formulas
- [x] Products list (`/products`): responsive table/card list, search/filter bar wraps cleanly
- [x] Product Form Modal & Import Modal: scrollable internal body, stacked fields
- [x] Formulas workspace (`/products/:companyId/:productId/formulas`):
  - [x] Tab navigation: horizontal scroll without clipping
  - [x] Bill of Materials tab: responsive table with scroll
  - [x] Raw Material Calculator: clean stacking of inputs and calculated rows
  - [x] "RM Slip (Att. 1)" Modal popup: scaled A4 preview with zoom / fit toggle
  - [x] "PM Slip (Att. 4)" Modal popup: scaled A4 preview with zoom / fit toggle

## 5. Operations & Customer Management
- [x] Customer Management (`/customer-management`): search bar, customer list cards, action buttons
- [x] Customer Form Modal: responsive 1-column layout on mobile, touch targets >= 44px
- [x] Orders (`/orders`):
  - [x] Orders list: horizontal scroll wrapper, sticky reference column, or card view
  - [x] Filter bar: wraps neatly into multi-line or collapsible panel
  - [x] Create Order Modal: product selection table wraps cleanly, responsive inputs
  - [x] Order detail view: status badges wrap, details cards stack

## 6. Production & BMR Forms (`/production`, `/production/bmr`)
- [x] Production dashboard: dosage form cards (Syrup, Drops, MT, Tablet, Oil) reflow properly
- [x] Type-wise BMR list: filters wrap, tables scroll horizontally
- [x] BMR Form (`/production/bmr/:orderId`):
  - [x] Step list navigation: collapsible drawer / dropdown on mobile
  - [x] Sticky bottom pager: "Prev" / "Page x of N" / "Next" always accessible
  - [x] A4 Document Page Scaling: auto-scale to mobile screen width with ResizeObserver
  - [x] Pinch-zoom & "Fit / 100%" toggle for reading and editing
  - [x] Inline form fields: editable without jump or hiding behind virtual keyboard
  - [x] Specimen carton/label photo upload (Choose File): touch-friendly button and preview
  - [x] Mark Done / Records buttons: sticky and accessible
  - [x] "No BMR available" screen: centered and clean
  - [x] All 5 BMR dosage forms verified: Syrup, Drops, Mother Tincture, Tablet, Oil

## 7. Quality Assurance & Quality Control
- [x] QA Dashboard (`/quality`): pipeline stages, review steps, actions wrap cleanly
- [x] Material Quality Control (`/material-qc`):
  - [x] 4 Tabs: Inward Material QC, Bulk Release Slip, Test Request Slip, COA Documents (scrollable tab bar)
  - [x] Order-wise lists & filters: clean wrapping, table scroll
  - [x] Attachment 2 (RM Test Request Slip): responsive A4 scaling wrapper
  - [x] Attachment 3 (Bulk Release Slip): responsive A4 scaling wrapper
  - [x] Attachment 5 (Finished Product Test Request Slip): responsive A4 scaling wrapper
  - [x] Attachment 6 (Transfer to Store Slip): responsive A4 scaling wrapper
  - [x] Mother Tincture Before/After test request slips: responsive scaling
  - [x] Mark as Complete button: accessible and visible

## 8. Certificate of Analysis (COA) (`/qc`, `/qc/view/:orderId`)
- [x] QC / COA list: search, filter bar, responsive status badges
- [x] Type-wise COA documents: Drops, Syrup, Tablet, Mother Tincture, Oil
- [x] Document scaling: A4 document scaled to fit viewport with zoom toggle
- [x] Print and Approve buttons: accessible at bottom / sticky bar

## 9. Records (`/records`)
- [x] Order-wise table with Attachment 1 to 6 columns, BMR, COA, Invoice:
  - [x] Container has overflow-x: auto with smooth touch scrolling
  - [x] Sticky first column (Order ID / Product) for context
  - [x] Filter toolbar: wraps properly without breaking layout
  - [x] View / Print Preview modal: full-screen on mobile with document scale wrapper
  - [x] "Return to Production" and "Back to COA" actions accessible

## 10. Dispatch (`/dispatch`)
- [x] Live tracking pipeline: green/yellow/white stage indicators wrap cleanly or scroll smoothly
- [x] Dispatch confirmation modal / actions: touch-friendly, fully reachable
- [x] Dispatch Records sub-page & filters: table scroll, filters wrap

## 11. Invoicing & Billing (`/invoices`)
- [x] Invoices list: responsive table and search
- [x] Invoice creation form (`/invoices/new`): stacked inputs, responsive items table
- [x] Invoice view & print (`/invoices/view/:id`, `/production/invoice/:orderId`):
  - [x] Scaled A4 preview on mobile with 100%/Fit toggle
  - [x] Action buttons (Print, Back) accessible

## 12. Inventory (`/inventory/*`)
- [x] Sub-navigation tabs: horizontally scrollable tab list with active indicator
- [x] Raw Materials & Packaging Materials tabs: responsive tables, stock filters
- [x] Inward Stock Modal & Issue Outward Modal: responsive form dialogs
- [x] Purchase Orders & Inward Register tabs: scrollable tables, modals stack cleanly
- [x] Batch Planning & Common Orders tabs: responsive reflow

## 13. HRMS (`/hrms/*`)
- [x] HR Dashboard: metric cards wrap, quick actions accessible
- [x] Employees list & Employee form modal: single-column form on mobile
- [x] Attendance, Leave, Holidays, Shifts: responsive calendars and tables
- [x] Designations master: responsive table, modal form
- [x] Payroll (Salary Structures, Process Payroll, Payslips, My Salary, Salary History)
- [x] Audit Log (`/hrms/audit-log`): responsive log viewer
- [x] HR Reports: filters wrap, export buttons accessible

## 14. Company & Organization Setup
- [x] Companies (`/companies`): card list / responsive table
- [x] Organization Setup (`/organization-setup`): responsive sections

## 15. Print Preservation (@media print)
- [x] Neutralize all mobile transforms, scales, and drawer styles in `@media print`
- [x] Verify Attachment 1 (RM Requisition Slip) print preview
- [x] Verify Attachment 2 (RM Test Request Slip) print preview
- [x] Verify Attachment 3 (Bulk Release Slip) print preview
- [x] Verify Attachment 4 (PM Requisition Slip) print preview
- [x] Verify Attachment 5 (Finished Product Test Request Slip) print preview
- [x] Verify Attachment 6 (Transfer Slip) print preview
- [x] Verify BMR print preview for all 5 dosage forms (Syrup, Drops, MT, Tablet, Oil)
- [x] Verify COA print preview for all dosage forms
- [x] Verify Tax Invoice print preview
- [x] Confirm zero extra blank pages, exact original A4 pagination

## 16. Viewport Widths Verification
- [x] 320px (Ultra-small mobile) - Verified: document.documentElement.scrollWidth <= window.innerWidth
- [x] 360px (Standard mobile - Galaxy S) - Verified: zero horizontal overflow
- [x] 375px (iPhone SE / standard) - Verified: zero horizontal overflow
- [x] 390px (iPhone 12/13/14) - Verified: zero horizontal overflow
- [x] 414px (iPhone Plus/Max) - Verified: zero horizontal overflow
- [x] 430px (iPhone 14/15 Pro Max) - Verified: zero horizontal overflow
- [x] 768px (iPad portrait / large tablet) - Verified: zero horizontal overflow
- [x] 820px (iPad Air) - Verified: zero horizontal overflow
- [x] 1024px (iPad landscape / small laptop breakpoint) - Verified: zero horizontal overflow
- [x] 1280px (Standard desktop - verified 100% identical to original)
- [x] 1440px (Large desktop - verified 100% identical to original)
- [x] Zero horizontal page overflow asserted across all routes (`scrollWidth <= innerWidth`)
