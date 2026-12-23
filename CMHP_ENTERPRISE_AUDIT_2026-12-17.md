# CMHP Pharmaceutical ERP — Enterprise Readiness Audit

**Audit date:** 17 December 2026  
**Scope:** Read-only source review, active frontend tests/lint/build, existing historical test logs, environment configuration review, and attempted read-only PostgreSQL metadata inspection.  
**Classification:** Prototype / controlled pilot. **No-go for broad production rollout or enterprise scale until P0 findings and release evidence are closed.**

## 1. Executive summary

The repository contains a substantial Django/PostgreSQL ERP and a React/Vite client, with domain modules for purchasing, receiving, inventory movements, batch planning, BMR, quality, sales orders, dispatch, invoices, HRMS, permissions, and Tally. There are good foundations: PostgreSQL is mandatory, REST authentication is deny-by-default, production settings require HTTPS and secure cookies, page access is resolved server-side, critical workflows use service functions/transactions/row locks, and the Tally posting flow uses a preview token, durable claim, duplicate checks, and post-import verification.

That is not enough evidence to call the system production-ready. The active frontend's lint command fails, the full frontend suite had one timeout (the isolated rerun passed), the production bundle has a 2.66 MB JavaScript entry chunk, and OCR currently runs synchronously behind a process-wide lock. Purchase scanning is deliberately disabled in production mode. No load test or production deployment/restore drill was evidenced. A read-only catalog query could not complete because there was no PostgreSQL listener on the configured local port, so actual schema/indexes/query plans were not inspected.

### Decision

- **Local development and supervised test-company pilot:** feasible with the existing safeguards and careful manual verification.
- **Real Tally sales posting:** narrow path only; posting is conditional on the issued dispatch invoice matching, and unsupported tax/charge cases are rejected.
- **Real Tally purchase posting:** **not enabled** by the current scan workflow.
- **Medium, large, or enterprise scale:** **not demonstrated**. Do not infer capacity from model counts or a successful build.
- **Regulatory readiness:** WHO-GMP-aligned code features exist, but no formal computer-system validation, qualification package, SOP mapping, or complete electronic-signature evidence was presented. A code review cannot certify GMP compliance.

## 2. Existing architecture discovered

### Runtime shape

```mermaid
flowchart LR
  U[Browser: React 19 / Vite] -->|HTTPS/API, JWT access token| API[Django 5 / DRF monolith]
  API --> DB[(PostgreSQL)]
  API --> M[Local media and document storage]
  API --> OCR[RapidOCR + PDF renderer, synchronous request path]
  API -->|HTTP to 127.0.0.1:9000| T[Tally ERP / TallyPrime]
  API --> A[Append-oriented audit records]
```

The active frontend is `frontend-junior`; the older `frontend/` tree is marked deleted in the existing working-tree changes. Backend settings install 27 domain apps (excluding Django/framework apps). Frontend `src/features/` has 22 feature areas. The backend is a modular monolith, not a microservice system. No Celery/RQ/Dramatiq or Redis-backed worker was found in the backend source/dependencies. The server calls OCR inline and the Tally adapter connects to loopback from the Django process.

### Backend app areas

`audit`, `authentication`, `batch_plans`, `batch_register`, `bmr`, `catalog`, `common`, `companies`, `customers`, `formula_imports`, `formulas`, `hrms`, `material_imports`, `material_requisitions`, `permissions`, `product_imports`, `products`, `purchasing`, `quality`, `quotations`, `receiving`, `sales_orders`, `stock_movements`, `store_preparation`, `stores`, `suppliers`, and `users`.

### Frontend feature areas

`audit`, `auth`, `bmr`, `companies`, `dashboard`, `dispatch`, `formulas`, `hrms`, `inventory`, `invoice`, `manufacturing`, `operations`, `organizationSetup`, `production`, `products`, `profile`, `qc`, `quality`, `records`, `store`, `suppliers`, and `workspace` (with additional shared components and services). Route-level lazy imports currently cover only a subset of the larger screens; most remain in the main entry chunk.

### API surface

`backend/config/urls.py` mounts common/catalog/receiving/quality/BMR/companies/purchasing/sales/HRMS/permissions/store/supplier/user URL modules. BMR URLs are included under several prefixes (`/api/v1/companies/`, `/api/v1/bmr/`, `/api/v1/`, and `/api/`). This may be compatibility history, but it increases the route surface and makes policy/documentation drift easier. Inventory the live route table and retire aliases only after checking clients.

## 3. Backend audit

### Strengths observed

- PostgreSQL-only configuration, short-lived access tokens, refresh-cookie handling, login throttling, explicit CORS origins, and separate local/production settings.
- `BoundedPageNumberPagination` caps page size at 100 and is used by many list endpoints.
- Important workflows in purchasing, receiving, batch planning, and related services use `transaction.atomic`, `select_for_update`, optimistic version checks, and database constraints. Examples include `apps/purchasing/services.py`, `apps/receiving/services.py`, and `apps/batch_plans/numbering.py`.
- Tally posting writes a durable claim before network I/O, rejects duplicate references, and verifies the imported voucher's party/date/reference/amounts/ledger rows. That is a sensible fail-closed pattern for an external financial side effect.
- The invoice scanner saves a versioned draft, checks a signed preview token, and blocks a second attempt. Real sales scans are compared against an issued dispatch invoice.

### Findings

| ID | Severity / confidence | Evidence and impact | Recommendation |
|---|---|---|---|
| B-01 | **High / confirmed limitation** | `backend/apps/bmr/scanned_invoices.py:132-136`: outside educational mode, Purchase posting checks configured users and then always raises “Purchase export disabled pending approved invoice authorization policy.” Supplier invoice scans can be drafts, but cannot be exported as real purchase vouchers. | Decide and document the authorization/approval policy first; then implement explicit purchase permission, approved supplier/ledger/tax rules, reconciliation, and tests before enabling. Keep disabled until that work is approved. |
| B-02 | **High / confirmed scalability risk** | `backend/apps/bmr/tally_views.py:24` targets the configured Tally port (default 9000) and the adapter uses `127.0.0.1`. If Django is hosted in the cloud and Tally is on a customer's PC, loopback points at the cloud host, not the PC; integration will not connect. | Choose deployment topology. For remote customers, use a locally installed authenticated connector/agent with outbound TLS, queued commands, identity binding, and replay-safe acknowledgements. Do not expose Tally's port publicly. |
| B-03 | **High / confirmed bottleneck** | `backend/apps/bmr/invoice_ocr.py:9,416-...` has a process-wide `Lock`; `ScanView.post` invokes `invoice_ocr.scan()` inline (`scanned_invoices.py:294-296`). Scans serialize per worker and occupy web workers while rendering/OCR runs. | Move OCR to a bounded worker queue after adding job status, upload lifecycle, idempotency, cancellation/timeout, retention, and a user-visible retry path. Benchmark before deciding worker count. |
| B-04 | **Medium / confirmed product-policy mismatch** | `frontend-junior/src/features/invoice/BillScanner.jsx:237,263` says only zero-GST sample bills can be pushed; backend `pilot_reasons()` in `scanned_invoices.py:103-120` checks date and ledger mappings but does not impose that zero-GST rule. | Put the same policy in a shared backend validation response and render it in the UI. Define supported GST, dates, round-off and invoice kinds once; prevent contradictory affordances. |
| B-05 | **Medium / confirmed unsupported sales cases** | `backend/apps/bmr/tally_sales.py:110-124` rejects IGST, discounts, cess, unsupported charges and unbalanced/unsupported tax cases. This is safe but means many legally valid invoice types cannot be posted through this integration. | Create an approved tax/charge mapping matrix; implement each supported case with reconciliation tests. Keep unknown cases draft-only. |
| B-06 | **Medium / route maintenance risk** | `backend/config/urls.py` mounts the BMR URL module at multiple prefixes. Duplicate aliases can make access-control review, API documentation and deprecation harder. | Generate a canonical endpoint inventory, test all aliases for identical auth/scope, document deprecation windows, then remove obsolete aliases. |
| B-07 | **Not evaluated dynamically** | No fresh backend test suite or view-to-database workflow run was possible under the no-database-reset rule and the configured local PostgreSQL port had no listener. Historical October test log is not evidence for the December working tree. | Run isolated backend tests in a dedicated disposable CI database, then stage/sandbox workflows using synthetic data. Do not use a client or production database as the test DB. |

## 4. PostgreSQL and data architecture

### What source shows

- `backend/config/settings/base.py` requires PostgreSQL and configures persistent connections (`CONN_MAX_AGE`, default 60 seconds) with health checks. Comments recommend PgBouncer for production above roughly 50 concurrent users.
- The app uses relational Django models, constraints, indexes and migrations; state-changing services use transactions and locks in important flows. This is a good baseline for a monolith.
- Pagination is bounded on many APIs. It is not universal proof that every list/report path is bounded; inspect all exports and operational dashboards at larger data volumes.
- Some client ERP state is persisted under `cmhp_erp_state_v5` in browser `localStorage` (`frontend-junior/src/store/persistence.js`). That creates a second persistence plane alongside PostgreSQL. It is unsuitable as the authoritative source for shared invoices, approvals, stock, QC or audit data.

### Actual database inspection result

The configured settings resolved to database name `cmhp_new_dev`, host `127.0.0.1`, port `5432`. The machine had **no local PostgreSQL listener** on port 5432. I attempted a catalog-only `READ ONLY` transaction; it did not complete and was stopped. No rows were read or changed. Therefore this audit **does not claim** to have verified live tables, indexes, migration state, row counts, constraints, bloat, query plans, lock waits, backup health, or restore health.

### Database actions before scale-up

1. Inspect the production-shaped schema in a confirmed staging copy; compare live DDL to migrations.
2. Capture `EXPLAIN (ANALYZE, BUFFERS)` for product/material search, stock balances/registers, batch lists, QC queues, dispatch and invoice history using synthetic representative volumes.
3. Verify indexes match tenant/store filters plus sort/date keys; check write amplification and duplicate/unused indexes before adding more.
4. Establish backup schedules, point-in-time recovery, encrypted off-site copies, retention, and a witnessed restore drill.
5. Calculate connection demand as worker processes × instances plus admin/worker headroom; use PgBouncer where deployment topology warrants it.
6. Define archival/retention for documents, OCR source files, audit logs and historical transactions before the table sizes become operationally painful.

## 5. Pharmaceutical workflow and data-integrity audit

The codebase has persisted domain apps for purchase requests/orders, receiving, quality, store movements, batch planning, formulas, production/BMR, dispatch, sales orders and invoice documents. That is stronger evidence than a UI page alone. Several workflow services have explicit status transitions, ownership checks, expected-version checks and row locks.

**Not proven end-to-end in this audit:** a real purchase-to-COA-to-invoice path across the running API and database; that every UI state change is persisted; transaction rollback across every workflow; all two-company/store IDOR cases; every QC/QA separation-of-duties rule; and approved/edit/void/revision behavior under concurrent users. The local database was unavailable and no test database was reset or created.

### Compliance interpretation

Audit records, revision models, QC/QA views and batch documents are useful controls, but they do not by themselves prove WHO-GMP-aligned operation or validated computerized-system compliance. Evidence still needed includes: approved user/role matrix; controlled SOPs; requirements-to-test traceability; IQ/OQ/PQ or equivalent validation; time synchronization; attributable electronic approval/signature semantics; audit-log access/retention/backup controls; document/version retention; and deviation/CAPA handling for system incidents.

## 6. Frontend audit

### Measured checks

- **Build:** passed with the active `frontend-junior` Vite 8.3.0 configuration. Main entry JavaScript was **2,656.93 kB** (**547.23 kB gzip**) and main CSS was **582.99 kB** (**93.93 kB gzip**). Vite warned about chunks over 500 kB and reported an ineffective dynamic import for `qaPipelineService.js` because the module is also statically imported.
- **Tests:** full suite result **67 files passed, 1 failed; 340 passed, 1 failed**. `ControlSampleRegisterTab.test.jsx` timed out at its 5-second test timeout. Running that file alone immediately afterward passed **2/2** in 4.79 seconds, indicating a suite-load/flakiness issue rather than a repeatable isolated failure.
- **Lint:** command exits 1: **1 error and 480 warnings**. The error is `src/context/PageAccessContext.jsx:232`, conditional call to `usePageAccessFallback`. That helper currently contains no React hooks, so the present report treats this as a real lint/maintainability blocker, not proof of a runtime hook-order crash. Rename/refactor it as a plain fallback-value helper or call a genuine hook unconditionally. Warnings include hook dependencies, setState-in-effect, unused variables, render purity and memoization patterns.
- React test output also reported an unstable selector returning a new array in `InvoiceViewPage.jsx:1000`, and whitespace children inside `<colgroup>` in invoice markup. These are confirmed warnings; fix the selector with a memoized selector and make the table markup valid.

### Frontend impact and recommendations

- At 100–500 users, large bundle size mostly affects startup/updates and slower client devices, not backend throughput. Lazy-load production, operations, invoice, HRMS, quality and dispatch routes; split PDF/print libraries; remove duplicated/unused imports and CSS; measure actual browser transfer and render timings.
- Fix the one lint error, then reduce the 480 warnings by severity. Start with hooks, unhandled errors and selector instability in critical invoice/production/QC flows.
- Fix the one flaky test with deterministic async waits or a better test boundary; do not merely raise the timeout without diagnosing why suite contention causes it.
- Review `localStorage` persistence carefully: keep only non-authoritative cache/UI preferences there. Move shared business state to server-backed APIs and reconcile optimistic updates with confirmed responses.
- Ensure API tables use server-side filtering/pagination at high cardinality; avoid loading all records and filtering in the browser.

## 7. Security audit

### Positive controls observed

- DRF defaults to `IsAuthenticated` with JWT authentication; access tokens are held in memory by the active frontend, while refresh uses an HttpOnly cookie.
- Login has an explicit anonymous rate limit. Production settings force `DEBUG=False`, explicit non-wildcard hosts, HTTPS/secure cookies/HSTS, and explicit HTTPS CORS/CSRF origins.
- Invoice/Tally endpoints have authenticated view classes and company page-access checks. The scanner applies file size/page/pixel limits and validates structured OCR fields before accounting.
- ORM/service design and explicit company/store permissions reduce common injection and cross-tenant risks; no SQL interpolation issue was established by this sampled review.

### Risks / verification gaps

| ID | Severity | Evidence / action |
|---|---|---|
| S-01 | Medium | Only login throttling was found; no global DRF throttle classes are configured. Add per-user/IP limits to expensive OCR, exports, search, and authentication-adjacent endpoints with operationally safe thresholds. |
| S-02 | High until verified | Two-company/store object-level isolation was not dynamically tested here. Add negative tests for guessed IDs on every read/write/export route, with users who have access to only one company/store. Server-side scope must remain authoritative even if UI controls are hidden. |
| S-03 | Medium | Loopback Tally HTTP assumes the Tally service is reachable from the Django host. Validate network isolation and local-agent authentication; never port-forward Tally 9000 from the public internet. |
| S-04 | Medium | Logging is console-only in `base.py`; no rotation/central retention, alerting, tracing or error monitoring evidence was found. Add structured logs with correlation IDs and redact tokens, invoice documents and personal data. |
| S-05 | High for regulated use | No evidence here of a completed security assessment, backup/restore proof, incident response, validated audit-record access model, or formal computerized-system validation. Treat as release gates, not assumed compliance. |

No credentials or secret values were included in this report.

## 8. Scalability and load testing

### Measured load results

**None.** No 50/100/250/500/1,000-user load run was performed. There are no measured P50/P95/P99 latencies, throughput, error rates, CPU/RAM, DB connection utilization, lock waits or slow-query profiles in this audit. The scale targets are evaluation targets, not claims.

### Main scaling constraints visible in source

1. OCR work runs inside request workers and is serialized per process by a lock.
2. Tally integration is a synchronous dependency on a local HTTP service; ERP availability can be coupled to Tally availability.
3. The frontend initial JS/CSS payload is large.
4. No asynchronous worker/cache infrastructure is present in the inspected backend dependencies/source.
5. No production server sizing, worker count, PostgreSQL configuration, PgBouncer deployment, CDN, autoscaling or monitoring configuration was provided.

### Scale assessment

- **Target A (100 concurrent users):** plausible only after production-like profiling and tuning; **not demonstrated**.
- **Target B (300–500 concurrent users):** **not supported by evidence**; would need measured application workers, DB pooling and background OCR/reporting.
- **Target C (1,000 users, 10M transactions, multi-country):** **not demonstrated and requires additional product/platform capabilities**: measured capacity, high availability, operational failover, data retention/archive strategy, multi-currency/tax/language design, facility/legal-entity policy, and reliable Tally connector fleet.

## 9. Infrastructure and deployment

Production security settings are thoughtfully separated from local settings, and the README describes HTTPS/reverse-proxy and backup considerations. In the repository paths reviewed, there was no evidenced checked-in container/orchestration/CI pipeline, production PostgreSQL parameter set, worker service, monitoring stack, or backup/restore execution report. This means deployment maturity is **unknown/low-evidence**, not proof no infrastructure exists elsewhere.

For a medium rollout, keep the modular monolith: two or more Django app instances behind a TLS reverse proxy, PostgreSQL with connection pooling, shared object storage for media, static frontend through a CDN, central logs/metrics/error tracking, routine encrypted backups with restore drills, and a bounded OCR/report worker. Add a local Tally connector where Tally remains on the customer's premises. Do not split into microservices without measured independent scaling or ownership needs.

For large scale, add HA database/failover, tested point-in-time recovery, read replicas only for reporting after query profiling, queue capacity limits, per-company observability, and a tested release/rollback pipeline. Multi-country operation needs a deliberate currency/tax/timezone/legal-entity data model; it is not a deployment-only change.

## 10. Tally / external integration

The Tally path is one of the stronger parts of the current slice: mapping checks verify company/ledger identity and parent groups; posting checks existing vouchers; a claim is committed before import; uncertain attempts are blocked; successful imports are re-read and compared to expected entries. This reduces duplicate posting risk.

Remaining constraints:

- Purchase scan export is blocked outside test mode pending authorization policy.
- Sales export rejects IGST, discount and cess cases and depends on a matching issued dispatch invoice.
- OCR mistakes can still produce wrong references/party/tax; Tally duplicate protection prevents a second push but does not correct the OCR data.
- In this work session, a generated dummy purchase bill contained disclaimer wording that OCR interpreted as the invoice reference; that was a faulty synthetic fixture, not a Tally defect. The user-visible duplicate guard then correctly blocked the repeated reference. Use the corrected synthetic fixture only for testing and inspect Tally Day Book/history before retrying ambiguous attempts.
- If Django and Tally are not on the same host, the current loopback connection will not reach the user's Tally machine. Cloud connector behavior has not been verified as implemented.

## 11. Testing and quality

### Current audit run

| Check | Result | Scope / caveat |
|---|---|---|
| Frontend full tests | 340/341 passed; 1 timeout | 67 files passed, one file failed; isolated rerun passed 2/2. |
| Frontend lint | Failed | 1 error, 480 warnings. |
| Frontend production build | Passed | Large entry JS/CSS and ineffective dynamic import warnings. Output was directed to a temporary audit folder. |
| Django backend tests | Not run | Backend test setup may create/flush/destroy a DB; no local PostgreSQL listener was available, and the request prohibits resetting a database. |
| Live DB catalog inspection | Not completed | Config pointed to local `cmhp_new_dev`; port 5432 had no listener. Only configuration metadata was read. |
| Load tests / Tally live import | Not run | No separate load-test environment or live test-company session was used in this audit. |

Historical repository logs dated 28 October 2026 report a backend run with 2,220 tests, 6 failures and 67 errors; a later frontend log reports 200/200 tests, while another frontend log reports one timeout. These logs predate this audit and do not prove the current branch's status.

### Missing high-value tests

- Full synthetic workflow from receipt and QC release through allocation, issue, BMR, QA release, COA, dispatch and invoice, asserting database state at each transition.
- Company/store IDOR matrix for every API route, including export/document download.
- Concurrent stock issue/return/receipt, batch numbering, approval and invoice post scenarios against PostgreSQL.
- Tally timeout-after-import, duplicate reference, wrong company, changed ledger mapping, missing ledger, retry/reconcile and exact ledger allocation cases.
- OCR golden fixtures for multiple layouts/languages, low-confidence GST/reference/date, footer disclaimers, rotated/low-resolution scans and multi-page/multi-invoice PDFs.
- Migration-upgrade testing from a production-shaped anonymized database and verified rollback/recovery plan.
- Browser E2E for real role combinations, company switching, offline Tally, and keyboard/mobile access.

## 12. Critical bugs and limitations register

### Confirmed

1. Active frontend lint fails due the conditional fallback hook call (lint-level blocker).
2. Full frontend test suite had one timeout; isolated rerun passes, so classify as likely flaky/load-sensitive pending repeat CI evidence.
3. Production purchase-scanner posting is intentionally disabled.
4. UI's zero-GST-only copy disagrees with backend pilot validation.
5. Frontend production build is oversized and emits chunk/dynamic-import warnings.
6. OCR is synchronous and serialized within each server process.
7. Project README's “Task 01 only” status is stale relative to the actual application.
8. Current Git workspace has extensive pre-existing changes, including staged deletions of the old frontend and backup/archive files. Verify these before committing/releasing; this audit did not change them.

### Potential / not proven

- Tenant leakage/IDOR: no vulnerability was confirmed, but full API-wide dynamic isolation testing remains outstanding.
- N+1 queries and missing indexes: cannot be decided from a schema-level static read alone; DB unavailable, and endpoints need query profiling.
- Cross-workflow data divergence between Redux/localStorage and PostgreSQL: multiple persistence planes exist; exact module-by-module authority needs a data-source map and E2E verification.
- Production backup/restore, monitoring, CI/CD, horizontal scaling and high availability: no execution evidence supplied.
- GMP/WHO compliance: not certifiable from source inspection alone.

## 13. Missing capabilities / release gates

- Approved, auditable purchase voucher authorization and posting.
- Clearly defined production/test company separation and operator approval policy.
- Local Tally connector architecture for cloud-hosted ERP.
- Background jobs for OCR, large imports, exports and heavy reports.
- End-to-end release evidence for critical regulated workflows.
- Cross-company/store adversarial authorization suite.
- Production-grade telemetry, alerting, backup/restore and recovery exercises.
- Multi-currency, country tax, branch/facility and language policies before international expansion.
- Formal GMP computerized-system validation package, where required by the operating quality system.

## 14. Technical debt

- 480 active frontend lint warnings, including hook dependency/state update, unused code, purity and memoization warnings.
- Large files and broad screen modules should be split only where it improves testability/ownership; avoid a wholesale rewrite.
- Duplicate/legacy API route prefixes and stale documentation increase maintenance risk.
- Client Redux/localStorage persistence alongside server-backed records creates source-of-truth complexity.
- Build setup reports both esbuild and OXC options, with OXC taking precedence; remove the ineffective option so CI output is unambiguous.
- Historical test output and audit reports are mixed with source/backups in the root. Keep generated artifacts and archival dumps outside the tracked source tree with a clear retention policy.

## 15. Scalability scorecard

Scores reflect **available evidence**, not a measured capacity ceiling.

| Category | Score | Evidence and main weakness |
|---|---:|---|
| Backend architecture (15) | 10/15 | Domain apps and service/transaction patterns are present; broad monolith and several special-case route aliases remain. |
| Database architecture (15) | 8/15 | PostgreSQL, constraints, locks and bounded pagination are present; live schema/query plans/restore status could not be inspected. |
| Scalability (15) | 4/15 | No load evidence; synchronous locked OCR, large frontend payload, no worker/queue evidence. |
| Security (15) | 10/15 | Strong auth/HTTPS defaults and server permission checks; API-wide tenant isolation, throttling and operational security not fully proven. |
| Pharmaceutical workflows (15) | 8/15 | Persisted domain modules and guarded transitions exist; complete real workflow and formal validation not verified. |
| Frontend architecture (10) | 5/10 | React routes/tests exist; lint fails, warnings are numerous, initial bundle is large, one suite timeout. |
| Testing and reliability (10) | 5/10 | Many tests exist; current frontend run has a timeout; backend current suite was not run and old log shows failures/errors. |
| Deployment and monitoring (5) | 1/5 | Secure production settings exist, but no current deployment/monitoring/restore/load evidence was provided. |
| **Total** | **51/100** | **Prototype / controlled pilot.** |

## 16. Recommended architecture

Keep a **modular Django monolith + PostgreSQL** for the current product. Preserve business boundaries by app/service; keep transactional invariants in backend services/database constraints. Use bounded asynchronous workers for OCR/import/report jobs, object storage for retained documents, and an authenticated local connector for on-prem Tally. Serve route-split static React assets from a CDN; keep the main ERP records in PostgreSQL and use browser storage only for non-authoritative cache/preferences. Add PgBouncer, HA/failover, read replicas and table partitioning only when measurements justify them. Microservices are not recommended without measured scaling or organizational reasons.

## 17. Prioritized improvement roadmap

Effort estimates are rough engineering days for one experienced engineer and exclude customer policy approval and formal QA/validation execution.

| Priority | Problem / current evidence | Recommended work and files | Benefit / risk / dependency | Effort and test strategy |
|---|---|---|---|---|
| **P0** | Real purchase export is blocked; authorization policy is unresolved (`scanned_invoices.py:132-136`). | Obtain accounting approval; implement purchase access/approval and supplier/ledger/tax rules in `scanned_invoices.py`, Tally policy/settings and tests. | Enables intended purchase workflow safely. High financial risk if enabled without signed policy. | 3–8 days after policy; isolated PostgreSQL API tests plus Tally test-company golden vouchers. |
| **P0** | UI/backend demo policy disagreement (`BillScanner.jsx:237,263`; `scanned_invoices.py:103-120`). | Centralize demo policy server-side and return machine-readable reasons; align UI copy/buttons. | Prevents accidental unsupported posting. Low-to-medium risk. | 1–2 days; unit tests for GST/date/mapping combinations and UI tests. |
| **P0** | Source of truth split between API/DB and persisted Redux state (`store/persistence.js`). | Inventory every entity's read/write path; migrate shared transactional data to backend-backed APIs; label demo/local-only state. | Prevents device-specific financial/stock/approval data. Medium migration risk. | 5–15 days, staged by module; two-browser/two-user persistence tests. |
| **P0** | No evidence for full tenant isolation or regulated workflow validation. | Build permission matrix and negative IDOR tests across companies/stores; map SOP/requirements to system tests and approval evidence. | Reduces cross-company and unauthorized action risk. Medium policy/test setup dependency. | 5–10 days for technical suite plus separate validation program. |
| **P1** | OCR blocks web workers and serializes per process. | Add task queue, job record/status, bounded worker, secure temporary file lifecycle, retry/reconcile semantics (`invoice_ocr.py`, `scanned_invoices.py`, frontend `BillScanner.jsx`). | Improves response capacity and worker health. Adds queue operations complexity. | 5–10 days; concurrency, timeout, idempotency and golden OCR tests. |
| **P1** | Tally loopback assumes service shares Django host (`tally_sales.py`). | Decide on-prem vs cloud; if cloud, implement a mutually authenticated outbound local agent and reconciliation protocol. | Enables reliable client-local Tally connectivity without public Tally exposure. Depends on deployment decision. | 10–20 days; reconnect, duplicate, offline and credential-rotation tests. |
| **P1** | Frontend test timeout and lint failure. | Refactor `PageAccessContext.jsx:230-232`; stabilize `ControlSampleRegisterTab` async test and CI; prioritize high-risk 480 warnings. | Reliable CI and fewer regressions. Low product risk. | 2–5 days; full frontend suite repeated in CI. |
| **P1** | 2.66 MB JS / 583 KB CSS entry payload. | Lazy-load major route chunks; split PDF/print dependencies; fix ineffective dynamic import; inspect CSS imports/Vite config. | Faster first load and lower client memory. Medium build config risk. | 2–4 days; bundle budgets and browser measurements on slow network/device. |
| **P1** | No measured DB or load capacity; local DB unavailable. | Restore a sanitized staging DB; profile critical list/search/summary endpoints; run increasing concurrent load tests. | Provides evidence for target A and capacity plan. Depends on staging and synthetic data. | 5–10 days setup/run; record P50/P95/P99, errors, DB/worker metrics. |
| **P2** | Logs/monitoring and recovery evidence are missing. | Structured centralized logs, metrics, traces, alerts, backup restore drills, release/rollback runbook. | Faster incident response and recovery. Depends on hosting platform. | 3–7 days initial setup; recurring restore/incident exercises. |
| **P2** | Stale onboarding docs and route aliases. | Update root README/status; publish canonical API list; deprecate duplicate URL mounts after client inventory. | Easier onboarding and smaller policy surface. | 1–3 days; URL contract tests and documentation review. |
| **P3** | Multi-country/10M-record ambitions. | Design currency/tax/legal entity/facility/i18n and retention policies; partition only if measured and needed. | Supports expansion without premature complexity. | Discovery 5–10 days; implementation estimate after business decisions and load evidence. |

## 18. Go / No-Go recommendation

**No-go for unsupervised production accounting or enterprise-scale claims today.** Keep the current Tally Educational/test-company mode supervised. Before production rollout, close the purchase authorization and demo-policy mismatch, decide the Tally hosting/connector topology, remove frontend lint failure, stabilize CI, verify server-side tenant isolation, and produce current backend/database/workflow/backup/load evidence in staging.

This recommendation does not say the project is unusable. It says the evidence currently supports a developing ERP and controlled pilot, not a validated, resilient, measured enterprise system.

## 19. Audit boundaries and change log

- Read source, settings (without printing secret values), project structure, git status, historical logs and frontend code.
- Ran the active frontend test suite, reran the one timed-out test in isolation, ran lint, and built into a temporary directory.
- Read the configured database name/host/port from Django settings. Confirmed no local PostgreSQL listener. Attempted only a read-only metadata query; stopped it when it did not return.
- Did **not** run backend tests because the runner may create/flush/destroy a test database and no isolated PostgreSQL test service was available. Did not run load tests, migrations, live Tally posting, or production commands.
- Did not edit or delete application code, tests, settings, databases, or pre-existing user changes. The report is a new file. Existing Git changes include hundreds of staged/unstaged/untracked paths, including deletions; confirm those independently before release.

## 20. Principal source references

- `backend/config/settings/base.py` — PostgreSQL, DRF/JWT, CORS, connection reuse, logging.
- `backend/config/settings/production.py` — HTTPS, secure cookies, HSTS and explicit-host validation.
- `backend/config/urls.py` — API route mounting and BMR aliases.
- `backend/apps/common/pagination.py` — bounded page size.
- `backend/apps/bmr/invoice_ocr.py` — OCR parsing, limits, process lock and summary-GST inference.
- `backend/apps/bmr/scanned_invoices.py` — scan validation, purchase gating, draft/claim/reconciliation flow.
- `backend/apps/bmr/tally_sales.py` — Tally HTTP adapter, supported accounting cases, duplicate and verification checks.
- `frontend-junior/src/features/invoice/BillScanner.jsx` — invoice scan UX and demo constraints.
- `frontend-junior/src/context/PageAccessContext.jsx` — page access context/fallback helper.
- `frontend-junior/src/store/persistence.js` — browser-side ERP state persistence.
- `frontend-junior/src/routes/AppRoutes.jsx` — active route loading strategy.
