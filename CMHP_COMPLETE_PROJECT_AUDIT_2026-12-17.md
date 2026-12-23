# CMHP Pharma ERP — Complete Project Audit

**Project:** `D:\CMHP_NEW`  
**Audit date:** 17 December 2026  
**Mode:** Strict read-only inspection. No app files, database rows, settings, environment variables, or Tally data were changed. No tests, migrations, builds, lint commands, database connections, or external integrations were run.  
**Prior reports reviewed:** `CMHP_ENTERPRISE_AUDIT_2026-12-17.md` and `CMHP_AUDIT_VALIDATION_2026-12-17.md`.

## A. Executive summary

### Overall condition

The repository contains a substantial Django/PostgreSQL ERP backend and a React frontend, with real backend workflow models and services for purchasing, receipts, stock movements, batch planning, BMR, QC/QA, dispatch, HRMS, user permissions, and Tally. Important backend code uses database transactions, row locks, optimistic versions, permissions, and integrity constraints. Those are meaningful foundations.

The active frontend is **hybrid**. Some routes call server APIs, while other currently reachable screens use service modules that read/write Redux and return a delayed mock response. The clearest consequential example is the active `/invoices` page: its invoice list/create/payment/cancel flow uses local Redux; creation resolves successfully after changing local state and rounds the calculated total to whole rupees. That means a user can see an apparent invoice success without creating a server invoice, and the displayed/accounted total can lose paise. The active `/inventory` Materials screen uses the backend `storeService`; an older Redux-only `MaterialsTab.jsx` exists but appears unreferenced by current routes. This audit does not treat that legacy file as an active stock defect.

Several operational questions remain unverified: API-wide tenant isolation, PostgreSQL schema/migration state, end-to-end purchase-to-stock/production-to-release/sales-to-Tally workflows, restore/recovery, and capacity. Existing audit reports describe frontend lint/test results, but preserved logs in this workspace are older and do not corroborate the December `frontend-junior` run. No load test has been executed. The current checkout also has extensive existing staged, unstaged, and untracked work, so its exact intended release contents are unclear.

### Readiness score

**35/100 — evidence-based engineering readiness score, not a certification.** It reflects the confirmed local-only active accounting path, mixed QA/service provenance, incomplete integration proof, and absent runtime/database/scale evidence. It is not a measured product quality score.

### Production readiness

**Not production ready for unsupervised accounting, inventory, regulated production, or enterprise-scale use.** The Tally Educational/test-company workflow can support supervised demonstrations. The code alone does not establish that every screen shown as complete writes to the backend.

### Most important blockers

1. `/invoices` uses local-only invoice/payment/cancellation methods and rounds totals to whole rupees.
2. Backend cross-company/store authorization has not been exhaustively tested with adversarial identities.
3. `backend/delete_demo_users.py` performs destructive database work at module top level; `backend/clear_operational_data.py` deletes broad operational/catalog tables when invoked. Neither is safe to import/run casually.
4. Production purchase scan posting is deliberately blocked; Tally loopback topology, OCR concurrency, and current frontend lint/test evidence require clarification.
5. Database, migration, backup/restore, and load evidence are absent for this environment.

### Scope and limits

Repository discovery found **1,178 non-generated files** under `rg --files` with generated directories excluded by path patterns (`node_modules`, build/dist, virtual environments, bytecode/cache, coverage, and `.git`). The count includes source, tests, docs, media, PDFs, archives, local audit outputs, and other artifacts; it is not a count of source files alone. The project has 27 backend app directories, 22 active frontend feature directories, 72 backend test files and 68 frontend test files by filename inventory. `backend/.env` and local demo credential/result files exist; their contents were not read or disclosed.

This is a broad static audit with route, service, model, configuration, test, and workflow sampling. It is **not** a line-by-line manual proof of every 1,178 file and cannot verify behavior that requires a running database/browser/service. Rows marked partial or not verified must not be treated as passed. Generated folders were excluded from detailed review; the complete list is in section B.

## B. Repository and module inventory

### Repository shape

- Backend: Django 5.2/DRF modular monolith; PostgreSQL is configured as the only database backend. `backend/apps` contains 27 domain apps and `backend/tests` contains 72 test files.
- Frontend: React 19, Redux Toolkit, React Router, Vite and Vitest in `frontend-junior`; `src` contains 462 files, including 68 test files. The old `frontend/` tree is staged as deleted in the current Git state. Do not assume an earlier frontend checkout is the current app.
- API route modules: company- and store-scoped routes plus common/auth routes. The BMR URL module is mounted at multiple compatibility prefixes.
- Integrations: Tally XML/HTTP, OCR using RapidOCR/Pillow/PDFium, CSV/XLSX/file handling, and browser persistence. No worker framework/queue was found in the declared backend requirements/source reviewed.
- Deployment: no checked-in Docker/Compose, Kubernetes, GitHub/GitLab CI, Procfile, or cloud deployment definition was found by repository filename discovery. This does not prove infrastructure is absent outside this checkout.
- Other root content: audit/remediation folders, Tally documents, PDFs, ZIPs, SQL/DB backups/dumps, local QA scripts/results, output/tmp artifacts, and a demo HTML. These are not all application source and require an owner-controlled retention/release policy.

### Backend app inventory

All listed apps have Python source; most have models, route/view code, and related tests. Presence does not mean complete or end-to-end verified.

| Backend app | Main responsibility | Static status |
|---|---|---|
| `audit` | Append-oriented audit events | Implemented; retention/access/immutability operational proof not verified. |
| `authentication` | Login, JWT refresh/logout, CSRF bootstrap | Implemented; browser/security behavior not dynamically tested here. |
| `batch_plans` | Batch plans, source snapshots, batch number allocation | Implemented with transaction/locking patterns; workflow not executed. |
| `batch_register` | Batch register reads | Implemented; data scope/runtime not verified. |
| `bmr` | BMR, order status/documents, dispatch/invoice history, Tally/scan | Implemented in backend; UI has separate local flows; production purchase scan intentionally blocked. |
| `catalog` | UOM, material/category, reorder settings, product types | Server API exists; active Materials UI uses server service paths. |
| `common` | Shared API, health, pagination/utilities | Implemented; route-specific behavior not exhaustively tested. |
| `companies` | Companies and memberships | Implemented; tenant isolation requires dynamic verification. |
| `customers` | Company customers | Implemented; frontend also has local service paths. |
| `formula_imports` | Formula import staging/validation | Implemented; import security/large-file behavior not run. |
| `formulas` | Formula revisions/approval | Implemented; approval separation-of-duties not exhaustively tested. |
| `hrms` | Employees, shifts, leave, attendance, payroll | Implemented; calculations and payroll release need full-domain validation. |
| `material_imports` | Material import workflows | Implemented; file/resource and duplicate behavior not run. |
| `material_requisitions` | Store-to-production requisitions | Implemented; end-to-end link to issue/receipt not executed. |
| `permissions` | Page/action/company/store permissions | Implemented; exhaustive cross-tenant and all-role negative matrix not run. |
| `product_imports` | Product import staging | Implemented; import/uniqueness execution not verified. |
| `products` | Company products | Implemented; active route backend use is distinct from legacy local product service. |
| `purchasing` | Requests, approvals, POs | Implemented; purchase invoice accounting workflow remains incomplete. |
| `quality` | Specs, QC, batch quality, COA/docs, control samples | Implemented; frontend mixes new APIs and local services; regulated validation absent. |
| `quotations` | Sales quotations | Implemented; lifecycle/invoice linkage not executed. |
| `receiving` | Goods receipts/container types/incoming inspection | Implemented; stock posting integration not executed. |
| `sales_orders` | Sales order lifecycle | Implemented; frontend has server-backed and older local paths. |
| `stock_movements` | Receipts, issues, returns, lot status, counts | Implemented with locks/transactions in core functions; database/concurrency proof absent. |
| `store_preparation` | Production/store preparation | Implemented; linked workflow not executed. |
| `stores` | Stores, memberships/access | Implemented; complete cross-store isolation not tested. |
| `suppliers` | Supplier directory | Implemented; invoice and quality linkage not fully verified. |
| `users` | User lifecycle and memberships | Implemented; page access alone does not replace all API object-scope tests. |

### Active frontend feature inventory

| Frontend feature | Source status | Notes |
|---|---|---|
| `audit` | Partial | UI/API surface small; immutable retention/access not established. |
| `auth` | Implemented/hybrid | Real JWT/refresh flow appears present; browser runtime not tested. |
| `bmr` | Hybrid | DB service exists; local storage fallback paths also exist. |
| `companies` | Hybrid | New user/company access APIs coexist with legacy `companyService`/mock-delay functions. |
| `dashboard` | Partial | Dashboard aggregates/calls several services; figures need authoritative API verification. |
| `dispatch` | Hybrid | Server-backed dispatch services exist; full allocation-to-invoice outcome not executed. |
| `formulas` | Implemented/hybrid | Service tests and API flows exist; approval/production linkage not fully verified. |
| `hrms` | Implemented/hybrid | Backend module is substantial; payroll and access require workflow execution. |
| `inventory` | Hybrid/dead legacy code | Active `CommonMaterialsTab` and current stock views use server service paths; legacy unreferenced `MaterialsTab` uses Redux `inventoryService`. |
| `invoice` | Hybrid; confirmed local-only `/invoices` register actions | `Invoice.jsx` calls local invoice/customer/order/product services; a separate invoice-history API exists. Tally scanner is a different flow. |
| `manufacturing` | Implemented/hybrid | Batch plans/requisitions API services exist; needs full workflow run. |
| `operations` | Legacy/mixed | Contains mock-delay service modules; `/operations` currently redirects to `/products`, but modules are imported by other screens. |
| `organizationSetup` | Partial | API and tests exist; full role/org provisioning not executed. |
| `production` | Hybrid | API sync and DB BMR service exist, but Redux/local fallback and generated invoice path remain. |
| `products` | Implemented/hybrid | Active product route has server-backed service; older local service paths remain in code. |
| `profile` | Partial/local | `profileService` uses mock delay/local state in portions. |
| `qc` | Hybrid | QC screens and API routes exist; status/COA release controls need dynamic role tests. |
| `quality` | Hybrid | Active route reads some batch/QC/QA data via Redux/local `qualityService` alongside backend pipeline APIs. |
| `records` | Partial | Document/record APIs exist; versioning, access, and export need verification. |
| `store` | Implemented/hybrid | API-backed receipt/issue services and tests exist; all inventory UI paths are not equivalent. |
| `suppliers` | Partial | Feature directory is minimal; supplier UI/API integration scope unclear. |
| `workspace` | Implemented/hybrid | Company context/local selection bridged to backend IDs; company switching needs isolation tests. |

### Required business feature classification

The labels below classify repository evidence, not successful runtime operation. “Implemented but not verified” means code exists for a server workflow, not that the workflow works end-to-end.

| Requested workflow/feature | Classification | Evidence and unresolved points |
|---|---|---|
| Product create/edit/status/code | Implemented but not verified | Backend `products` and `catalog` models/views/services and frontend product API routes exist. Uniqueness, active route parity, and DB constraint behavior not executed. |
| Raw material/UOM/supplier/reorder | Implemented but not verified | Backend catalog and supplier relationships exist; active `CommonMaterialsTab` uses server services. Conversion and cross-store data must be verified. |
| Purchase request/approval/PO | Implemented but not verified | Backend `purchasing` services, models, endpoints, tests exist. Approval policy and concurrency not run. |
| Supplier purchase invoice/Tally purchase | Partially implemented | Scanner draft/educational test flow exists; production scan posting is explicitly disabled pending policy. Supplier ledger reconciliation not verified. |
| GRN/receipt/QC/stock movement | Implemented but not verified | Backend receiving and stock movement modules contain service/view logic. No DB-backed PO→receipt→QC→stock execution. |
| Purchase return | Partially implemented | Return/disposition paths exist in stock movement services; supplier credit/financial linkage not demonstrated. |
| Inventory/warehouse/lot/negative stock | Implemented but not verified | Backend movement and lot models/services/locks exist; active stock/material pages have server-service paths. Real DB concurrency, store separation, valuation and reconciliation not verified. Legacy local-only components remain in tree. |
| Production plan/material allocation/issue | Partially implemented | Batch plan and stock issue/custody services exist; full requisition-to-issue-to-production linking not executed. |
| Yield/wastage/partial production/cancel | Partially implemented | Production custody and return/disposal events exist. Complete formula/yield accounting and reversal invariants not dynamically proved. |
| BMR creation/stage/document/lock | Implemented but not verified | Backend BMR, document revisions, statuses and services exist. Some frontend BMR paths use IndexedDB/localStorage fallback; signature semantics are not established. |
| QC/QA/retest/release | Partially implemented | Batch-quality service includes transactional QC/QA outcomes and stage changes; segregation, unauthorized transitions and audit evidence not fully tested. |
| COA generation/PDF/approval | Partially implemented | Document/COA references and revision/approval services exist; PDF field correctness, source test-result mapping and duplicate issuance not executed. |
| Customer/orders/quotations | Implemented but not verified | Backend customer/sales-order/quotation apps exist. Active SalesOrdersPanel calls API services; older `operationsService` remains local. Pricing/credit limits require policy. |
| Dispatch/allocation/invoice linkage | Partially implemented | Dispatch and invoice history code exists; active invoice register creation remains local. Partial dispatch/reversal consistency not tested. |
| GST/payment/ledger/accounts | Partially implemented | Tally educational/accounting path exists; production sales supports narrow mappings; purchase scan posting disabled; `/invoices` local register uses whole-rupee rounding. |
| HR/user/roles | Implemented but not verified | HRMS and RBAC APIs exist. Payroll arithmetic, maker/checker separation, full object isolation and employee/user linkage need validation. |
| Tally connector and reconciliation | Partially implemented | XML/HTTP path, preview/claim/duplicate verification and history exist; loopback host assumption and limited supported cases. No real posting performed here. |

## C. Complete issue register

Severity means release urgency: **P0** critical release blocker, **P1** high, **P2** medium, **P3** low. “Confirmed” means source proves the behavior; “risk/not verified” is not asserted as an exploit or failed runtime.

| ID | Module | Issue | Severity | Evidence status | Business impact | Recommended action |
|---|---|---|---|---|---|---|
| A-01 | Invoicing/finance | Active `/invoices` list/create/payment/cancel path is Redux/local only; invoice creation rounds total to whole rupees. | P0 | CONFIRMED | Apparent invoice success is not persisted to backend; paise may be lost, balances/history diverge. | Replace with server-authoritative invoice APIs and decimal paise reconciliation; keep local demos visibly separate. |
| A-02 | Inventory frontend debt | Legacy `MaterialsTab.jsx` and `inventoryService.js` contain Redux-only mock material/stock mutations, but the current `/inventory` route renders `CommonMaterialsTab` and does not import `MaterialsTab`. | P3 | CONFIRMED as dormant code | No active-route defect established from this file; accidental reuse could reintroduce non-persisted material/stock changes. | Keep it out of production routes; remove or clearly mark the dead implementation only after confirming no external imports. |
| A-03 | Destructive utilities | `delete_demo_users.py` performs DB deletions at import/top level; `clear_operational_data.py` deletes broad tables on invocation without environment/confirmation guard. | P1 | CONFIRMED | Accidental import/run can remove users, audit associations, operational, catalog and stock records. | Disable/remove from routine path only after owner review; require explicit safe DB identity, dry-run/confirmation and admin-only execution. |
| A-04 | Tenant security | Company/store IDOR matrix not run across every API/read/write/export/document path. | P1 | NOT VERIFIED | A missed scope check could disclose or mutate another tenant’s data. No exploit confirmed. | Build API-to-scope inventory and negative tests in isolated DB before rollout. |
| A-05 | QA/QC | Active Quality page mixes backend pipeline with local Redux quality/batch/QC/QA service reads and mock-delay behavior. | P1 | CONFIRMED | UI state and server state may disagree; QC/QA actions/results may be browser-local in specific paths. | Trace each active tab/action to API and remove local authoritative mutations; display saved-server status. |
| A-06 | Tally purchase | Production scanned-purchase export deliberately fails closed pending authorization policy. | P1 | CONFIRMED, intentional | Production purchase scanner cannot create a supplier voucher. | Obtain finance approval and implement control model; do not bypass current gate. |
| A-07 | Educational Tally | UI’s zero-GST/sample-only posting rule is not enforced by backend educational policy. | P1 | CONFIRMED | Authorized test operator can send a mapped taxable/non-sample test voucher directly to API. | Decide policy and enforce it on server, then align UI text. This is not a demonstrated arithmetic mismatch. |
| A-08 | OCR | OCR/rendering executes synchronously in requests under process-global lock. | P1 | CONFIRMED code; impact unmeasured | Concurrent scans serialize per worker and occupy request workers. | Measure, then implement bounded async job processing if justified. |
| A-09 | Tally connectivity | Adapter connects to `127.0.0.1:9000`; remote ERP cannot reach a customer’s PC Tally through that loopback. | P1 | CONFIRMED implementation; topology conditional | Cloud-hosted ERP integration fails unless Tally is on same host or a connector exists. | Decide topology; build authenticated outbound agent if remote customer Tally is required. |
| A-10 | Data/platform | PostgreSQL schema, migration state, query plans, recovery and active DB unavailable to this audit. | P1 | NOT VERIFIED | Cannot certify data integrity, query/index health, migration parity or recovery. | Provide isolated sanitized PostgreSQL/staging and run approved verification later. |
| A-11 | Scale/platform | No load test or measured concurrency/latency evidence. | P1 | NOT VERIFIED | 100–500 user or high-volume capacity claims are unsupported. | Define target journeys/SLOs and load test isolated staging. |
| A-12 | Frontend quality | Audit reports lint failure and one test timeout; current December artifacts not preserved in matching form. | P1 | PARTIALLY CONFIRMED | CI reliability and hook-quality remain uncertain; prior totals cannot be independently reproduced from existing logs. | Capture current artifacts, fix helper pattern, reproduce timeout without merely extending timeout. |
| A-13 | Local data architecture | Redux state persists to localStorage; additional BMR/QC/document fallbacks exist. | P1 | CONFIRMED, module scope partial | Shared transactional data may be device-specific where local paths are used. | Entity-by-entity source-of-truth inventory; server is authoritative for shared records. |
| A-14 | Security/regulated operations | Backup/restore, incident response, security review, audit retention/access, and formal validation evidence absent from supplied repository evidence. | P1 | NOT VERIFIED | Cannot claim regulated production readiness or reliable recovery. | Obtain controlled operational/quality evidence; do not infer compliance from code. |
| A-15 | Sales accounting | Sales Tally export rejects IGST, discounts, cess and unsupported tax/charge shapes. | P2 | CONFIRMED | Valid invoice types require manual workflow; unsupported cases must remain draft-only. | Approve tax matrix and add case-by-case golden voucher tests. |
| A-16 | API maintainability | BMR URL module mounted under multiple prefixes. | P2 | CONFIRMED | Larger undocumented route/auth policy surface; no actual alias bypass shown. | Inventory clients and scopes, then deprecate aliases safely. |
| A-17 | API security | No global DRF throttling shown; OCR and other expensive endpoints need explicit rate limits. | P2 | PARTIALLY CONFIRMED | Authenticated users may exhaust expensive endpoint resources; no abuse observed. | Inventory endpoint controls, add cost-based limits and queue caps. |
| A-18 | Frontend performance | Audit reports oversized initial JS/CSS and ineffective split; December measurements lack matching preserved artifacts. | P2 | PARTIALLY CONFIRMED | Slower initial load likely on weak devices/networks; no browser timing measured here. | Preserve build artifact and measure; split route/PDF dependencies against budget. |
| A-19 | Frontend access | `usePageAccess()` fallback grants UI view/edit functions if provider is absent. | P2 | CONFIRMED code, guarded in normal App tree | Accidental missing provider can expose UI controls; backend should still deny API calls. | Fail closed and test provider-absent/restricted states. |
| A-20 | Frontend quality | Invoice product selector allocates a fresh array per selector call; table markup warning reported. | P2 | CONFIRMED source pattern | Unnecessary rerenders/console warnings; no accounting data error established. | Memoize selector and validate invoice table/print layout. |
| A-21 | Configuration | `.env.example` contains placeholder secret/password values; production settings enforce HTTPS/hosts but do not visibly reject the example secret value. | P2 | CONFIRMED placeholder; deployment use unknown | If copied unchanged to production, predictable signing secret is a risk; no actual deployed secret was inspected. | Add deployment secret validation/secret manager check; rotate any exposed/placeholder deployment credentials. |
| A-22 | Repository governance | Extensive staged/unstaged/untracked files and archived backups/artifacts; old frontend is staged deleted. | P2 | CONFIRMED current Git state | Release may include/remove unintended content; review baseline is unclear. | Owner-reviewed diff manifest and clean release commit; do not clean/reset this tree casually. |
| A-23 | Documentation | Root README status described as stale in prior audit; multiple overlapping Tally/audit guides exist. | P3 | PARTIALLY CONFIRMED | Onboarding and deployment guidance may conflict. | Choose canonical guides and update status after owners approve. |
| A-24 | Expansion | Multi-country/currency/tax/high-volume support is not demonstrated. | P3 | NOT VERIFIED / requirements absent | Cannot promise 10M records, 500 concurrent users, or multi-country use. | Gather requirements and measurements before expansion design. |

## D. Security findings

### Confirmed vulnerabilities

**No confirmed remote authentication bypass, SQL injection, cross-company data disclosure, or cross-store IDOR was proven by this read-only pass.** Do not interpret this as a clean penetration test.

### Confirmed security-relevant design risks

- `backend/delete_demo_users.py` has executable database deletion at module import time, without a `__main__` guard. It deletes audit rows/role memberships and users with `demo_` prefix within a transaction. The file sets `DJANGO_SETTINGS_MODULE` to local only if it is not already set, so environment/database selection is not a hard safety boundary.
- `backend/clear_operational_data.py` deletes rows from many operational and catalog models via unscoped `.objects.all().delete()` in one transaction when invoked as a script. It has a `__main__` guard, but no explicit DB identity assertion, preview, or confirmation. It preserves users/companies/stores but deletes core business records and product/material data.
- `PageAccessContext.jsx` fallback grants view/edit in the UI when provider context is absent. Normal `App.jsx` currently wraps application routes in `PageAccessProvider`; no API bypass follows from this alone.
- `.env.example` contains a placeholder secret; production code needs a deployment-time check against known placeholder values. No actual secret value was read.

### High-impact unverified security risks

- No two-company/two-store adversarial matrix ran. Static helpers often scope by company/store, but this is not a substitute for route-by-route tests.
- No API-wide file upload/download traversal, ownership, or export authorization test was executed.
- Login throttling is configured; a global cost-based throttle for OCR/import/export/search was not evidenced.
- Production settings define HTTPS, secure cookies, HSTS, explicit host/origin validation. Actual reverse proxy, CORS/CSRF, secret manager, TLS, and network controls were not available for inspection.
- No deployed Tally port/network exposure was tested; never expose port 9000 publicly as a workaround for loopback topology.

## E. Database and data integrity findings

- PostgreSQL-only settings are present; local audit report says there was no listener at configured `127.0.0.1:5432`. This audit did not connect to any database. Live schema, actual migration application state, constraints, rows, indexes, query plans, locks, bloat, backup and restore remain **NOT VERIFIED**.
- Source inspection found 24 backend model files and substantial use of decimal fields, check/unique constraints, `transaction.atomic`, `select_for_update`, and optimistic versions. These are positive source indicators; they do not prove deployed constraints or concurrency outcomes.
- Core backend receipt and issue services include transaction/lock patterns. End-to-end PO→GRN→QC→stock and batch issue/custody transactions were not executed, so cross-model transaction/rollback consistency remains unknown.
- The `/invoices` frontend register uses local Redux and JavaScript `Number`; create logic computes line tax and then applies `Math.round(rawTotal)` to whole rupees. It dispatches `addInvoice` locally and returns the mock delayed result. Payment and cancellation use the same service family. This is a confirmed financial correctness/persistence defect for that route.
- LocalStorage Redux persistence key is `cmhp_erp_state_v5`. Rehydration fills several empty arrays with seed data and partitions some company slices. This creates local state and test/demo fallback complexity. No localStorage data was inspected or changed.
- Migrations are spread across most apps, with migration changes/new files in the existing dirty working tree. Without PostgreSQL, `makemigrations --check`, actual migration graph/application state, and production-shaped upgrade test were not run.
- Decimal precision, stock constraints, referential integrity and immutable history must be confirmed against live PostgreSQL after a sanitized staging DB is approved.

## F. Pharmaceutical workflow findings

| Workflow | Source evidence | Status | Main evidence gap/risk |
|---|---|---|---|
| Purchase request → approval → PO | `purchasing` models/services/views and tests | Implemented but NOT VERIFIED end-to-end | Approval roles, concurrency, vendor terms and PO revisions need execution. |
| PO → goods receipt → inspection → stock | `receiving` and `stock_movements` modules/services | Partially implemented / NOT VERIFIED | No DB-backed complete receipt test here; return/reject and inventory effect need reconciliation. |
| Production plan → formula → material issue | `batch_plans`, `formulas`, `material_requisitions`, `stock_movements` | Partially implemented / NOT VERIFIED | Full reservation/allocation/issue quantities, unit conversion and rollback not proven. |
| Production → BMR → custody/yield | `bmr` services/models, stock production custody events, frontend BMR DB service | Partially implemented / NOT VERIFIED | Some client local/IndexedDB fallback; operator/equipment/signature semantics and persisted completeness unknown. |
| QC → QA → COA → batch release | `quality/batch_quality_services.py`, BMR status/document paths | Partially implemented / NOT VERIFIED | Segregation of duties, retest, scope, correct source result mapping, unauthorized changes, and final release not run. |
| Order → allocation → dispatch → invoice | `sales_orders`, stock, dispatch/BMR document and invoice history code | Partially implemented / NOT VERIFIED | UI invoice register is local-only; cancellation/reversal and partial dispatch consistency unknown. |
| Batch traceability | Models contain company, batch, material, movement and document relations/snapshots | Implemented in pieces / NOT VERIFIED end-to-end | No single executed trace from supplier lot through batch/COA to customer dispatch. |

### Compliance interpretation

Source has revision/document, audit, approval, and traceability features. There is no evidence here of approved SOP mapping, requirements-to-tests traceability, IQ/OQ/PQ (or equivalent), validated electronic signature meaning, immutable independent audit storage, time synchronization, controlled retention, witnessed restore, or deviation/CAPA operation. **WHO-GMP or other regulatory compliance cannot be claimed from this code review.**

## G. Frontend/backend integration findings

### Confirmed active local-only financial path

- Active route `/invoices` renders `frontend-junior/src/features/invoice/Invoice.jsx` via `AppRoutes.jsx`.
- `Invoice.jsx` loads invoice rows with `invoiceService.getInvoices()` and loads companies/customers/orders/products through local service calls (`Invoice.jsx:287–292`). It calls `invoiceService.createInvoice()` (`:594`), `recordPayment()` (`:635`), and `cancelInvoice()` (`:665`).
- `invoiceService.js` reads Redux (`getInvoices`/`getInvoice`), dispatches `addInvoice`, dispatches payment/order updates, and returns `delay(...)` from `store/mockApi.js`; there is no backend POST in these methods. `createInvoice` computes numeric tax and sets `total: Math.round(rawTotal)` (`invoiceService.js:249–298`).
- The same screen also contains a server-backed invoice-history fetch, and Tally education/scanner uses separate API endpoints. These server paths do not make the local register's mutations server-persisted.

**Impact:** An apparent UI “created/paid/cancelled” result on this route is browser-local and can disagree with invoice history, another user/device, server reports, and Tally. Whole-rupee rounding can make totals disagree with GST/printed invoices. Do not use this route for live books until the path is replaced/clearly isolated as a demo.

### Inventory route and legacy service

- `frontend-junior/src/features/inventory/Inventory.jsx` is the active `/inventory/*` route tree. It imports and renders `CommonMaterialsTab`, not `MaterialsTab.jsx`.
- `CommonMaterialsTab.jsx` calls server functions from `features/store/storeService` for material listing, create/edit/status, import and store-specific register actions.
- Legacy `MaterialsTab.jsx` calls `inventoryService`, which reads Redux and dispatches local item/receipt/QC/issue/return/adjustment actions behind `delay()`. A repository-wide import search found no component importing this `MaterialsTab.jsx`. Treat it as dormant code, not an active-route defect. Recheck reachability before removing/reusing it.

### Confirmed mixed QA/QC path

`Quality.jsx` is active at `/quality` and loads batches/QC/QA records via `qualityService` along with new backend `qaPipelineService` and requisition APIs. `qualityService.js` reads Redux and writes Redux for some of these flows. Therefore status panels and actions can have different authority depending on tab/action. Each visible control needs explicit API provenance and persisted-response verification.

### Production, company, profile, BMR paths

- `productionService.js` triggers an API background sync for orders but serves current Redux data first; `createInvoiceFromOrder()` dispatches a local invoice and returns delayed data. BMR database service coexists with local storage fallback. Treat production/records as hybrid.
- `companyService.js`, `operationsService.js`, `qualityService.js`, `invoiceService.js`, `inventoryService.js`, and `profileService.js` contain mock-delay/local-state methods. Some are used by active components; some are legacy/indirect. Static search alone cannot establish every method is reachable.
- `SalesOrdersPanel.jsx` uses `salesOrdersService` API functions, unlike the legacy `operationsService` methods. This demonstrates why module-level “API implemented” is not sufficient; route/action mapping is necessary.

## H. Performance and scalability

### Code-based risks (not measured outcomes)

1. OCR runs inline and serializes within each process (`invoice_ocr.py:9,416–448`; called from scanner endpoints). Request latency and throughput are unknown.
2. Tally calls are synchronous with an 8-second transport timeout, and destination is loopback. Tally outages can hold API requests; cloud-to-client transport is not implemented in reviewed adapter.
3. Initial bundle size is reported by the previous audit as 2.66 MB JavaScript/583 KB CSS; current December artifacts were not preserved in matching form. Older build logs from November report different sizes.
4. Local Redux services load complete arrays and browser-filter results. Server pagination is present for many backend APIs, but not every UI path uses those APIs.
5. Postgres `CONN_MAX_AGE` default is 60 seconds; connection demand needs to be sized against worker/instance count and pool mode.
6. N+1 and missing-index status is UNKNOWN. Without runtime DB/query plans, source count/index snippets cannot establish it.

### Measured performance results

**None in this audit.** No claims are made for 4,000 products, 10,000 materials, 100,000 movements, 10,000 orders, 500 concurrent users, large exports, or 10M transactions. Capacity is **UNKNOWN**.

## I. Previous audit comparison

No code fixes were made in either previous review. Current source still supports the following statuses. Extensive existing Git changes mean a clean baseline/diff chronology is not available; “still confirmed” refers to the current working tree, not a comparison against an immutable release commit.

| Previous finding | Current assessment |
|---|---|
| B-01 production purchase disabled | Still confirmed; intentional authorization gate. Educational test posting separately exists. |
| B-02 Tally loopback | Still confirmed; severity depends on hosting topology. |
| B-03 synchronous locked OCR | Still confirmed; impact not load-measured. |
| B-04 GST UI/backend rule mismatch | Still confirmed as policy/copy gap; arithmetic divergence itself not supported by source. |
| B-05 unsupported Tally sales cases | Still confirmed. |
| B-06 duplicate BMR route mounts | Still confirmed; lower-severity maintenance risk. |
| B-07 backend/Postgres tests not run | Still not verified; no tests run in this audit. |
| S-01 throttle risk | Partially confirmed; auth login limit exists, global expensive-endpoint rate controls not evidenced. |
| S-02 company/store isolation | Not verified; no vulnerability confirmed. |
| S-03 loopback network risk | Partially confirmed; network exposure not checked. |
| S-04 console logging | Partially confirmed; repository uses console handler, host-level aggregation unknown. |
| S-05 regulated security/recovery evidence | Not verified; remains a release gate for regulated operations. |
| Frontend conditional fallback hook lint | Source pattern still present; helper has no hooks, so runtime hook-order defect is not established. Current lint count artifact not corroborated. |
| Frontend 341 tests/one timeout | Audit-reported only; current matching test logs unavailable. Older logs are from a different frontend tree and 200-test run. |
| Frontend bundle size | Previous report figures only; current matching build artifact unavailable. |
| Invoice selector/table warnings | Selector pattern present; low-level warning. |
| LocalStorage/Redux source-of-truth split | More severe than previous report suggested due confirmed active `/invoices` and Materials local service paths. |
| PostgreSQL unavailable | Prior local check is accepted as audit evidence; no live schema was inspected. This audit made no DB connection. |
| No load testing | Still confirmed as no evidence; capacity unknown. |
| New finding: active invoice register local + whole-rupee rounding | Newly identified and confirmed; critical financial/UI-server mismatch. |
| New finding: legacy Materials tab local service | Confirmed as dormant/unreferenced code; not established as an active production-path defect. |
| New finding: dangerous cleanup scripts | Newly identified and confirmed from source; not executed. |
| New finding: placeholder production secret not rejected | Newly identified configuration risk; no deployed secret examined. |

## J. Prioritized remediation roadmap

No work in this roadmap was started. Any source edits require explicit approval after this report.

### Phase 0 — Critical safety and release blockers

| Task | Dependencies | Evidence required to close |
|---|---|---|
| Disable or clearly mark `/invoices` local demo mutations; implement server-authoritative create/payment/cancel and decimal paise totals. | Invoice API contract, finance policy, backend invoice/payment model decision. | API tests + PostgreSQL persistence tests; two-user history consistency; GST/rounding matrix; Tally reconciliation. |
| Confirm active Inventory screens remain on server service paths; keep dormant Redux-only `MaterialsTab` unreachable or retire it after import review. Make active UI success contingent on persisted API results. | Confirm any external/dynamic imports and define offline/draft behavior. | API integration tests for create/edit/deactivate, GRN/QC/issue/return/adjust, company/store isolation and concurrent stock. |
| Put dangerous maintenance scripts behind explicit environment/database checks and safe operator workflow; audit their usage history if relevant. | Data owner review; confirm script use and DB target. | Static guard tests and safe dry-run output in disposable DB; prove production DB refused. |
| Define and execute two-company/two-store negative authorization matrix. | Disposable PostgreSQL, two companies/stores, restricted identities. | Route-by-route 403/404 evidence for reads/writes/downloads/exports and positive authorized cases. |
| Preserve production Tally purchase block until authorized accounting policy exists. | Finance/accounting approval. | Written policy plus test-company golden voucher and explicit deny tests before any enablement. |

### Phase 1 — Functional and data integrity fixes

| Task | Dependencies | Evidence required |
|---|---|---|
| Map each active screen/action to API → view/service → model and state whether DB, browser cache, or demo-only. | Route inventory and role set. | Signed-off action matrix; no user-visible “saved” claim without persisted acknowledgement. |
| Reconcile active Quality route between `qualityService` local state and backend QA/QC pipeline APIs. | Quality release rules and data ownership. | DB-backed QC/QA retest/release/COA workflows; role segregation; audit history. |
| Complete PO→receipt→inspection→stock, production issue→custody→BMR, and order→dispatch→invoice transaction tests. | Staging PostgreSQL with synthetic records. | Persisted before/after state, rollback, duplicate and concurrent operation evidence. |
| Validate GST, pricing, discount, quantity/unit conversion, rounding, payment, and invoice cancellation rules. | Finance/tax owner. | Approved test vectors with expected ledger totals and independent accounting review. |

### Phase 2 — Security and authorization

| Task | Dependencies | Evidence required |
|---|---|---|
| Review all company/store scoped endpoints, document downloads, imports, and general URL aliases. | Canonical route map. | Automated adversarial IDOR matrix and code owner review. |
| Fail closed in frontend access fallback and prove API remains authoritative. | Page access/provider contract. | Provider missing/restricted/expired tests plus backend deny evidence. |
| Add cost-based throttles to OCR/import/export/search and queue caps. | Proxy/client-IP and load profile. | 429 and resource-protection tests without disrupting approved workflows. |
| Validate secrets, refresh token, CORS/CSRF, TLS proxy, logs, and dependency update policy in deployment. | Actual deployment configuration. | Security configuration review and safe secret-rotation exercise; no secrets in report. |

### Phase 3 — Performance and scalability

| Task | Dependencies | Evidence required |
|---|---|---|
| Load-test selected journeys with realistic data on isolated staging. | Staging DB, instrumentation, SLA. | P50/P95/P99 latency, throughput, errors, worker/DB/lock metrics. |
| Measure OCR queueing and throughput; introduce bounded asynchronous workers if warranted. | Capacity target, secure file lifecycle, queue ops. | Concurrent golden scan, timeout, retry/idempotency, cleanup and queue-saturation tests. |
| Profile high-cardinality list/report routes and query plans. | PostgreSQL and representative synthetic volume. | Explain plans, bounded pagination, query count and index evidence. |
| Split measured heavy frontend routes and establish asset budget. | Current production build artifact. | Bundle diff plus slow-device/network browser timing and print tests. |

### Phase 4 — Architecture and maintainability

| Task | Dependencies | Evidence required |
|---|---|---|
| Retire or isolate legacy Redux/mock services from production routes. | Screen/API action matrix; offline/demo decision. | Source search and route tests prove production screens cannot succeed via mock `delay()`. |
| Clarify canonical BMR URLs and remove dead aliases only after client inventory. | API consumers list. | URL contract/deprecation tests. |
| Resolve stale docs and move archives/backups outside source release input under data governance. | Repo owner approval. | Reviewed file manifest and repeatable release packaging. |

### Phase 5 — Operational and regulatory readiness

| Task | Dependencies | Evidence required |
|---|---|---|
| Establish central logs/metrics/alerts and redaction/retention. | Host platform and privacy policy. | Staging alert exercise and retention/access evidence. |
| Prove encrypted backup, point-in-time recovery, restore, and rollback. | Isolated environment and retention policy. | Witnessed restore with RPO/RTO record. |
| Complete regulated-system requirements traceability and qualification where applicable. | Quality system, SOPs, intended use and risk analysis. | Approved qualification package, electronic record/signature semantics, audit controls and change control. |
| Decide Tally local/remote topology and operate connector fleet if needed. | Deployment model and threat assessment. | Identity/replay/offline/recovery/network tests and support runbook. |

## K. Final verdict

## Prototype

The project is beyond a static mockup: it has a large backend, models, permission systems, transactional services, tests, and a working supervised Tally Educational path. But the active `/invoices` register still contains local mock-backed invoice/payment/cancel operations. Database and tenant isolation have not been dynamically established, production purchase posting is disabled, and there is no measured load or recovery evidence. “Controlled Pilot Ready” would overstate the readiness of the entire ERP; only selected isolated flows are suitable for supervised demonstrations in the configured test company.

## Files expected to change after approval

Initial candidates only; final list should follow the action-to-API trace and policy decisions:

- Invoice persistence/calculation: `frontend-junior/src/features/invoice/Invoice.jsx`, `invoiceService.js`, `InvoiceViewPage.jsx`; relevant backend invoice/dispatch APIs and models; `backend/tests/test_dispatch_invoice.py` plus new payment/invoice tests; `frontend-junior/src/features/invoice/InvoiceViewPage.test.jsx` and related tests.
- Inventory legacy cleanup/reachability: `frontend-junior/src/features/inventory/inventoryService.js`, `tabs/MaterialsTab.jsx`; verify no external import before removing. Active material persistence is in `tabs/CommonMaterialsTab.jsx` and `features/store/storeService.js`; test those API routes instead.
- QA/QC integration: `frontend-junior/src/features/quality/Quality.jsx`, `qualityService.js`, `qaPipelineService.js`; backend `quality`/`bmr` modules and targeted tests.
- Maintenance safety: `backend/delete_demo_users.py`, `backend/clear_operational_data.py`; add safe script tests/docs after owner review.
- Tenant, database, load and operations: exact files cannot be named until test findings establish concrete gaps; likely permission/view tests, CI/staging configuration, deployment/backup/monitoring assets.
- Tally purchase policy/connectivity: `backend/apps/bmr/scanned_invoices.py`, `tally_sales.py`, `tally_views.py`, education policy tests; only after finance and topology approval.

## Inspection summary and finding totals

- **Inspected:** 27 backend app directories; 22 frontend feature directories; active route table; backend URL modules; key model/service/view workflows; test filenames and historical evidence files; authentication/page permissions/settings; Tally/OCR integration; Redux/localStorage and active invoice/inventory/quality paths; cleanup scripts; repository Git status and top-level deployment/config files.
- **Excluded from detailed source review:** generated `node_modules`, build/dist output, virtual environments, bytecode/cache, coverage, `.git`; binary media/PDF/archive contents were not treated as executable source. Actual `.env` and local credentials values were not read. No inaccessible source module was silently treated as passed; modules that could not be functionally executed are marked not verified in the tables.
- **Not performed:** tests, lint, build, database connection/query, migration check, browser E2E, load test, Tally call/post, production infrastructure scan, or destructive script execution.
- **Issue register count:** **24** findings — **P0: 1; P1: 12; P2: 8; P3: 3.** Status counts across the register: confirmed implementation/condition 15; partially confirmed 4; not verified 5. Some findings combine multiple evidence dimensions; see individual rows.

The P0/P1 classification is based on production consequence and evidence gaps, not on a claim that every unverified risk is an existing exploit. This is an audit report only. No fixes have been made.
