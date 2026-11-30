# Module implementation matrix — Stage A

Source assessment at cc0f555. All runtime verdicts are NOT RUN. “Implemented” indicates a mounted feature with source for a persisted path. It does not certify every action. For exact API methods, model fields and test paths see 01_PROJECT_AUDIT.md.

| Module | Frontend | Backend API / persistence | Permissions | Existing coverage anchor | Status |
|---|---|---|---|---|---|
| Authentication and workspaces | /login, /workspace-select, /profile | /api/v1/auth/, users, JWT token blacklist | Authentication, workspace and membership guards | test_auth.py, workspace.test.js | IMPLEMENTED |
| Companies and roles | /companies, User Management | companies, permissions, users APIs; CompanyMembership, CompanyRole and StoreRole | Company management, role assignment and store scope | test_company_management.py, test_role_management.py | IMPLEMENTED |
| Dashboard | /dashboard, /inventory, /hrms | Store and HR summaries plus client-side projections | Workspace and summary scope | test_store_summary.py, OverviewTab.test.jsx | PARTIAL |
| Products and imports | /products, /inventory/products | companies products and import APIs; Product, ProductImportRow | Product view/create/edit/delete/import | test_products.py, test_product_imports.py | IMPLEMENTED |
| Materials, specs and units | /inventory/materials | catalog and specification APIs; Material, UnitOfMeasure, MaterialSpecification | Catalog, specification and shared store rights | test_catalog.py, test_material_specifications.py | IMPLEMENTED |
| Suppliers | /inventory/suppliers | suppliers API; Supplier | Supplier view and maintenance | test_suppliers.py | IMPLEMENTED |
| Customers and quotations | /customer-management, order customer picker | company customer and quotation APIs; Customer, Quotation | Company customer/quotation actions | test_customers.py, test_quotations.py | IMPLEMENTED |
| Purchase requests and orders | /inventory/orders | company/store purchasing APIs; PurchaseRequest, approval rounds, PurchaseOrder | Store purchasing actions and approval | test_purchase_requests.py, test_purchase_orders.py | IMPLEMENTED |
| Receiving and incoming QC | Inventory purchasing and /material-qc | store receiving and quality APIs; GoodsReceipt, GoodsReceiptLine, IncomingInspection | Receiving post and incoming QC decisions | test_receiving.py, test_incoming_inspections.py | IMPLEMENTED |
| Warehouse stock, lots and register | /inventory/stock and material register | stock summaries, movements and balances; StockMovement, LotQualityStatus | Store scope plus company visibility | test_stock_movements.py, StockTab.test.jsx | IMPLEMENTED |
| Physical count / cutover | Stock & Lots | physical-count and cutover draft endpoints and models | Store stock access | test_stock_movements.py | PARTIAL |
| Formulas and revision approval | Product formula workspace | company formula APIs; Formula, FormulaRevision, FormulaLine, contributor history | Formula view, edit, submit, approve | test_formulas.py, test_formula_approval.py | IMPLEMENTED |
| Sales orders | /orders | company sales-order APIs; SalesOrder and SalesOrderLine | sales_orders.view/create/edit/confirm/delete | test_sales_orders.py, test_sales_order_confirmation.py | IMPLEMENTED |
| Batch Planning | /inventory/batch-planning, Orders handoff | batch-plans, requirement-preview, allocate-number; BatchPlan and BatchNumberAllocation | batch_plans.view/create/allocate_number and order/formula access | test_batch_plans.py, test_batch_number_allocation.py | PARTIAL |
| Material requisitions | Batch Planning requisition section | store requisition APIs; MaterialRequisition and rounds | Create, submit and approve are distinct; contributor restrictions | test_material_requisitions.py | IMPLEMENTED |
| Material issue, consumption and returns | /inventory/issue-return | material-issues, production-custody, material-returns; issue, movement, custody and return records | stock_issue.view/create/post, store/company scope | test_material_issues.py, test_production_custody.py | IMPLEMENTED |
| Production status | /production | persisted ProductionOrderStatus plus Redux projection | BMR / production action checks | erpSlice.production.test.js | PARTIAL |
| Typed batch QC and QA | /qc, /quality | batch-quality case, QC decision, QA release; BatchQualityCase, BatchQualityDecision | batch_quality.view/qc_decide/qa_release and action scopes | test_batch_quality.py | IMPLEMENTED |
| QC slips | /material-qc | company QC slip endpoints and aliases; QcSlipRecord | Company and slip action permissions | test_p0_dispatch_qc.py, materialQcSlips.test.jsx | IMPLEMENTED |
| Retention samples | /inventory/control-samples | company control-samples and pending-batches; ControlSample | control_samples.view/create/edit/dispose | ControlSampleRegisterTab.test.jsx | IMPLEMENTED |
| BMR, COA and Records | /production/bmr, /quality, /records | company BMR, quality documents and order-document routes; BMRDocument, COADocumentAttachment, OrderDocumentRecord | Document and release permissions per action | test_bmr.py, test_document_management.py, RecordsPage.test.jsx | IMPLEMENTED |
| Finished goods and allocation | Stock & Lots finished-goods tab | company finished-goods, bay and allocation APIs; FinishedGoodsStock, FinishedGoodsPlacement, FinishedGoodsAllocation | finished_goods.view/post and sales-order permission for allocation | test_batch_quality.py, test_dispatch_invoice.py | IMPLEMENTED |
| Dispatch | /dispatch | tracking, confirm and history; DispatchRecord and OrderDispatchAuditLog | Company scope and BMR/batch-plan permissions | test_dispatch_invoice.py, test_p0_dispatch_qc.py | PARTIAL |
| Invoice sheet and History | /invoices, /production/invoice/:orderId | order invoice document and invoice-history; OrderDocumentRecord | Company document actions | test_dispatch_invoice.py | IMPLEMENTED |
| Payments and cancellation | Invoice register and editor | Redux payment/cancel paths in invoiceService.js and InvoiceViewPage.jsx | Client UI gating; authoritative write behavior not established | No persisted payment lifecycle test identified in this pass | FRONTEND ONLY |
| Accounts ledger | Invoice register balances and payment views | No authoritative accounts ledger identified in the source sweep | Unverified | Unverified | NEEDS VERIFICATION |
| Reports/export/print | Inventory register, Records, HR reports | Source-specific data APIs and frontend print/export transformers | Inherits data-source scope | StockLedgerTab.test.jsx, grnNotePrint.test.js | IMPLEMENTED |
| HRMS | /hrms subroutes | company HRMS APIs and HRMS models | Role and company-specific permissions | Source registered; workflow coverage needs follow-up | NEEDS VERIFICATION |
