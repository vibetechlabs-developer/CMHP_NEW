# CMHP ERP — Independent Audit Finding Validation

**Review date:** 17 December 2026  
**Project:** `D:\CMHP_NEW`  
**Source report reviewed:** [`CMHP_ENTERPRISE_AUDIT_2026-12-17.md`](D:/CMHP_NEW/CMHP_ENTERPRISE_AUDIT_2026-12-17.md)  
**Review mode:** Read-only source and existing-evidence inspection. No tests, migrations, database writes, settings changes, Tally operations, or application edits were performed.

## Executive result

The audit’s principal code findings are mostly supported by the implementation. Two qualifications materially change interpretation:

1. **Purchase voucher scan posting is disabled for production-mode scanned bills**, but the code does permit the tightly gated educational test-company flow. This is an intentional product/policy gate, not an accidental broken branch. It must remain disabled until finance approves the control model.
2. The reported GST concern is a **demo-policy/copy mismatch**, not an arithmetic disagreement demonstrated by source. Frontend and backend both round line gross, discount, and tax to paise using half-up behavior for valid entered precision. The backend does not enforce the UI’s claimed “zero-GST only” educational restriction, though it does require superuser and test-company gates.

The OCR lock and synchronous request calls are real. They establish a concurrency bottleneck, but no measurements were supplied to establish the original “High” severity as a demonstrated outage/capacity issue. The frontend lint error is real and currently appears not to be a runtime hook-order defect because the fallback helper invokes no hooks. The reported 341-test timeout and isolated rerun are described by the audit but could not be independently tied to a preserved current-run log: the checked-in workspace logs are dated October/November and show a different frontend tree and test count.

No PostgreSQL listener was present on the configured local port when the audit checked, and no load test was run. These are **evidence gaps**, not proof that PostgreSQL or load capacity fails in the deployment environment. No newly discovered, source-proven critical data-loss or cross-tenant exploit was established in this read-only pass. A frontend fallback that grants permissive UI capabilities when the page-access provider is absent was found; it is not a backend authorization bypass, but it deserves a fail-closed guard and a regression test.

## Validation method and evidence limits

- Read the complete enterprise audit report and inspected the referenced active backend and `frontend-junior` source, including scanner validation/posting, OCR, Tally transport/settings, page access, invoice UI, URL mounts, and Redux persistence.
- Read available test source and existing lint/test/build artifacts. No tests were rerun; the request is read-only and the developer workflow also prohibits running tests unless asked.
- Existing `_audit_frontend_tests*.log` files are from October 2026 and the older `frontend` tree. `verify_tests.txt`, `verify_lint.txt`, and `verify_build.txt` are from November 2026. They do **not** independently establish the December audit’s claimed `frontend-junior` run totals or timeout location. The December results below are attributed to the audit report unless an artifact is explicitly identified.
- Static inspection cannot certify production deployment topology, active infrastructure, database health, tenant isolation across every API, or regulated computerized-system validation.

### Status and severity guide

- **CONFIRMED:** inspected source or direct supplied evidence establishes the stated condition.
- **PARTIALLY CONFIRMED:** one part is established; impact, scope, or supporting evidence remains unresolved.
- **FALSE POSITIVE:** the reported implementation defect is not present as described.
- **NOT VERIFIED:** the question requires runtime/environment evidence not available in this review.
- Validated severity describes the practical risk supported by current evidence, not just a possible worst case.

## Finding-by-finding validation

### B-01 — Purchase scan export is disabled outside educational mode

- **Original severity:** High / confirmed limitation.
- **Validated severity:** High as a production capability gap; not a production safety defect.
- **Status:** CONFIRMED.
- **Exact files:** `backend/apps/bmr/scanned_invoices.py`; `backend/apps/bmr/tally_education.py`; `backend/tests/test_invoice_scanner.py`; `backend/tests/test_tally_education.py`.
- **Relevant code:** `accounting()` in `scanned_invoices.py`; `EducationView.post()` in `tally_education.py`.
- **Technical evidence:** `accounting()` routes to an educational branch only when `DEBUG`, `TALLY_LOCAL_SAMPLE`, and destination `CMHP PHARMA TEST` all match. That branch requires an active superuser and evaluates `pilot_reasons()`. Outside that branch, purchase first checks `TALLY_PURCHASE_USERS`, then unconditionally raises “Purchase export disabled pending approved invoice authorization policy.” Thus a configured user list alone does not enable production purchase export. The education endpoint separately requires the educational configuration, superuser, and configured operator. The test file has a mocked-Tally purchase test, which exercises a test path, not proof of an authorized production purchase path.
- **Business impact:** Customers cannot post supplier bills from this scanner into a real Tally company. They can still prepare drafts; manual Tally entry remains available. Calling this “broken” would be misleading because the code intentionally fails closed pending policy.
- **Root cause:** Supplier-invoice authorization, approval, accounting mapping, and reconciliation policy has not been approved/implemented for production posting.
- **Recommended solution:** Keep the gate. Obtain finance/quality approval for who may post, supplier identity, ledger/tax/rounding rules, approval evidence, cancellation/retry/reconciliation, and duplicate-reference behavior. Then implement a separately authorized pathway with backend enforcement and test-company acceptance evidence.
- **Dependencies:** Accounting owner policy; Tally deployment topology; approved supplier/tax/ledger mapping; API-level permission matrix.
- **Regression risks:** Duplicate or misclassified supplier liability; wrong tax/input-credit ledger; retries after uncertain Tally response; accidental production posting from educational workflow.
- **Verification test required:** Negative tests prove ordinary users and all production purchase requests remain blocked. After policy approval only, isolated PostgreSQL/API tests and golden vouchers in a disposable Tally company prove allow/deny matrix, balances, tax split, duplicate retry, timeout/reconciliation, and audit trail.

### B-02 — Tally HTTP transport assumes local loopback

- **Original severity:** High / confirmed scalability risk.
- **Validated severity:** High if ERP is cloud-hosted and Tally is on the client workstation; otherwise Low/Medium depending on same-host deployment.
- **Status:** CONFIRMED for the implementation; deployment impact is conditional.
- **Exact files:** `backend/apps/bmr/tally_sales.py`; `backend/apps/bmr/tally_views.py`; `TALLY_CLOUD_AGENT_ARCHITECTURE.md`; `TALLY_CLOUD_AGENT_IMPLEMENTATION_PLAN.md`.
- **Relevant code:** `request()` / HTTP adapter in `tally_sales.py`; Tally diagnostic and posting views in `tally_views.py`.
- **Technical evidence:** `tally_sales.py` constructs `HTTPConnection("127.0.0.1", port, timeout=8)`; default port is 9000. A source search found no implemented local-agent client in the reviewed BMR implementation. The cloud-agent documents are design/planning evidence only, not proof of a deployed connector.
- **Business impact:** A Django process on a remote host will connect to its own loopback, not a customer's PC. The integration therefore cannot reach customer-local Tally in that topology.
- **Root cause:** Transport is process-local while the likely Tally installation can be customer-local; hosting topology has not been bound to a supported connector design.
- **Recommended solution:** Record supported deployment topology. If Tally stays on premises while ERP is remote, design and implement an authenticated outbound connector with company/device identity, encrypted channel, bounded queue, replay-safe acknowledgement, audit/reconciliation, and key rotation. Do not expose port 9000 publicly.
- **Dependencies:** Deployment decision and threat model; B-01 finance posting policy; monitoring and recovery design.
- **Regression risks:** Replayed financial commands, wrong company/device binding, lost acknowledgements, duplicate post after disconnect, connector credential leakage.
- **Verification test required:** Same-host integration test plus connector offline/reconnect, wrong-identity, timeout-after-import, replay, credential rotation, and network-exposure tests in isolated environments.

### B-03 — OCR runs synchronously and is serialized per process

- **Original severity:** High / confirmed bottleneck.
- **Validated severity:** Medium pending concurrency/latency measurements; potentially High for substantial concurrent scanning.
- **Status:** CONFIRMED.
- **Exact files:** `backend/apps/bmr/invoice_ocr.py`; `backend/apps/bmr/scanned_invoices.py`; `backend/apps/bmr/tally_education.py`.
- **Relevant code:** `scan(upload)`; `ScanView.post()`; `EducationView.post()`.
- **Technical evidence:** `invoice_ocr.py` creates a module-level `threading.Lock` and holds it around upload decoding, PDF rendering, image processing, OCR reconstruction, and preview creation. Both scanner request handlers invoke `invoice_ocr.scan()` directly before returning their HTTP response. This serializes OCR calls in each Python process and occupies the request worker for the full work duration. File limits exist (12 MB, PDF page cap, image pixel cap), which reduce but do not remove the concern.
- **Business impact:** Slow scans queue behind one another per process; web workers can be tied up, increasing latency for scans and potentially other API traffic. Actual users/throughput at which this becomes harmful is unknown.
- **Root cause:** CPU/render-bound work is performed in the synchronous web request path under one process-wide critical section.
- **Recommended solution:** Measure representative scans first. If needed, place OCR behind a bounded worker queue with explicit job state, retry/idempotency, upload lifecycle/retention, cancellation/timeouts, and user-visible progress. Consider whether the lock is required for OCR engine safety and whether a bounded process pool is safer than removing it.
- **Dependencies:** Object storage/temporary-file policy; background queue/worker operations; telemetry; capacity target.
- **Regression risks:** Job duplication, document retention/privacy, stale job state, out-of-order completion, unbounded queue growth, OCR engine thread/process safety.
- **Verification test required:** Golden OCR fixtures; concurrent load tests at selected worker counts; latency and queue depth; request timeout, cancellation, retry/idempotency, and file cleanup tests.

### B-04 — Educational zero-GST instruction disagrees with backend gate

- **Original severity:** Medium / confirmed product-policy mismatch.
- **Validated severity:** Medium for accidental/unexpected test-company vouchers; not a demonstrated arithmetic defect.
- **Status:** CONFIRMED for policy mismatch; FALSE POSITIVE if interpreted as a GST arithmetic mismatch.
- **Exact files:** `frontend-junior/src/features/invoice/BillScanner.jsx`; `backend/apps/bmr/scanned_invoices.py`; `backend/apps/bmr/tally_education.py`; `backend/tests/test_invoice_scanner.py`; `frontend-junior/src/features/invoice/BillScanner.test.jsx`.
- **Relevant code:** `outsideSample`, submit button and help text in `BillScanner.jsx`; `pilot_reasons()` and `accounting()` in `scanned_invoices.py`; preview/post actions in `EducationView.post()`.
- **Technical evidence:** The UI says the ERP demo accepts only the zero-GST sample and locally disables the push action for other taxable bills. The server's `pilot_reasons()` enforces FY 2026–27 day 1 or 2 and required mapped ledgers, but does not enforce zero GST, sample party, or exact sample product. Educational `accounting()` allows GST entries when corresponding ledgers are mapped and request comes through the gated superuser/operator path. Therefore a direct API request can bypass the UI-only zero-GST/sample restriction and create a test-company voucher. The UI and backend both calculate per-line gross, discount, and GST using paise rounding equivalent to Decimal half-up for accepted quantities/rates/percent precision; the reviewed code does not substantiate a general arithmetic divergence.
- **Business impact:** Test company may receive a valid but unintended taxable/other non-sample voucher, confusing Day Book review and demo state. Destination gates materially limit this to the test environment when those gates are correctly configured.
- **Root cause:** Educational posting policy is partly expressed in UI-only conditions/copy instead of a shared authoritative backend policy.
- **Recommended solution:** Decide whether education should accept only the zero-GST fixture or allow mapped GST examples. Enforce the chosen rule in backend validation and return structured reason codes; render that response in UI. Do not claim the arithmetic differs unless a reproducible input demonstrates it.
- **Dependencies:** Test-company policy and ledger mapping; B-01 separated production authorization.
- **Regression risks:** Over-restricting legitimate GST demos or accidentally relaxing production policy; frontend/backend date or line rounding drift.
- **Verification test required:** Direct API tests for taxable/non-taxable, GSTIN, party/product, date, round-off, and ledger mapping combinations under authorized and unauthorized actors; property/equivalence tests for frontend/backend monetary calculations.

### B-05 — Several sales voucher types are deliberately unsupported

- **Original severity:** Medium / confirmed unsupported sales cases.
- **Validated severity:** Medium for sales matching these cases; low for invoices within the supported rule set.
- **Status:** CONFIRMED.
- **Exact files:** `backend/apps/bmr/tally_sales.py`; `backend/apps/bmr/scanned_invoices.py`; `backend/tests/test_tally_sales.py`; `backend/tests/test_invoice_scanner.py`.
- **Relevant code:** `accounting()` / sales-entry building in `scanned_invoices.py`; Tally sales payload validation in `tally_sales.py`.
- **Technical evidence:** `tally_sales.py` rejects IGST, discounts, and cess absent separate mapping, and validates CGST/SGST rates and total reconciliation. Scanned production sales also require exactly one matching issued dispatch invoice and equality of party/date/total and ledger allocation. This is a narrow supported subset, not arbitrary invoice posting.
- **Business impact:** Some legally valid invoices cannot be posted through the integration and require another workflow. Rejection is safer than silently posting a wrong ledger split.
- **Root cause:** No approved mapping/serialization model exists for all tax/charge cases.
- **Recommended solution:** Publish the supported-case matrix, maintain unsupported bills as draft-only, and expand one case at a time after finance approval and Tally golden-voucher validation.
- **Dependencies:** B-01 authorization design; tax matrix and customer-company configuration.
- **Regression risks:** Tax duplication, rounding drift, wrong state/interstate classification, discount/cess misposting, and disagreement between invoice and dispatch record.
- **Verification test required:** Parameterized backend tests per tax/charge combination plus import/re-read reconciliation tests against isolated Tally for each newly approved case.

### B-06 — BMR routes are mounted through compatibility prefixes

- **Original severity:** Medium / route maintenance risk.
- **Validated severity:** Low (maintenance/documentation risk; no distinct authorization defect established).
- **Status:** CONFIRMED.
- **Exact files:** `backend/config/urls.py`; `backend/apps/bmr/urls.py`.
- **Relevant code:** Project `urlpatterns`; BMR `urlpatterns`.
- **Technical evidence:** `apps.bmr.urls` is included under `/api/v1/companies/`, `/api/v1/bmr/`, `/api/v1/`, and `/api/`. The module contains endpoints with both company-scoped and general patterns. Static route inspection establishes aliases, not that every alias has identical behavior or is actively called.
- **Business impact:** Larger API surface to document, permission-review, support, and deprecate; risk of client drift. No data breach or permission bypass was demonstrated.
- **Root cause:** Compatibility/general routes have accumulated without an evidenced canonical endpoint retirement process.
- **Recommended solution:** Inventory resolved routes and clients; compare permission/company scoping for every alias; document deprecation before removal.
- **Dependencies:** Client/version inventory and URL contract policy.
- **Regression risks:** Breaking old client integrations; accidentally removing a route still used by frontend or external clients.
- **Verification test required:** Route-resolution/API contract tests and auth/company-scope equivalence tests for each retained alias.

### B-07 — Current backend test/database workflow evidence is incomplete

- **Original severity:** Not evaluated dynamically.
- **Validated severity:** High as a release-evidence gap; no backend defect inferred.
- **Status:** NOT VERIFIED.
- **Exact files/evidence:** `backend/config/settings/base.py`; backend test modules; audit report’s local PostgreSQL check.
- **Relevant code:** Database configuration and Django tests requiring the configured database.
- **Technical evidence:** The report states the active backend suite was not run because no PostgreSQL service was available and the runner might create/flush a test database. No evidence in this review establishes a December current-branch backend suite result. Historical October logs are not current-branch evidence.
- **Business impact:** Database constraints, transaction behavior, and integration workflows lack current-run proof; this does not establish they fail.
- **Root cause:** No isolated, disposable PostgreSQL CI/test service was evidenced for this audit run.
- **Recommended solution:** Add a dedicated CI database or disposable staging test service, with explicit safeguards proving it cannot target development/client production DBs.
- **Dependencies:** Safe CI database lifecycle, sanitized fixture strategy, and migration baseline.
- **Regression risks:** Accidental tests against non-disposable data; nondeterministic tests due shared state; confidence inflation from mocks alone.
- **Verification test required:** Current backend suite on a disposable PostgreSQL DB, migration-upgrade tests, and focused API/integration tests for critical workflows.

### S-01 — No global API throttling was found for expensive endpoints

- **Original severity:** Medium.
- **Validated severity:** Medium; higher if OCR is publicly reachable at meaningful traffic.
- **Status:** PARTIALLY CONFIRMED.
- **Exact files:** `backend/config/settings/base.py`; `backend/apps/bmr/scanned_invoices.py`; `backend/apps/bmr/tally_education.py`; authentication views.
- **Relevant code:** DRF defaults and scan handlers.
- **Technical evidence:** The audit/source review reports login throttling but no global DRF throttle classes. OCR is reachable through authenticated scanner requests and has upload/page/pixel limits, but a per-user/IP request limit was not evidenced. This review did not exhaustively inventory throttle behavior across all apps.
- **Business impact:** Authorized accounts could consume OCR CPU/memory repeatedly; noisy clients may degrade shared service. No exploit or observed abuse was established.
- **Root cause:** Cost-based rate limits are not shown as a shared API policy.
- **Recommended solution:** Inventory endpoint-specific controls, then set operationally safe per-user and per-IP limits for OCR/import/export/search. Add queue capacity and observability with clear 429 behavior.
- **Dependencies:** Deployment proxy identity configuration; OCR queue/worker capacity.
- **Regression risks:** Blocking legitimate batch use; incorrect client IP behind proxies; retry storms.
- **Verification test required:** Authenticated repeated-request tests, proxy/IP attribution tests, and load tests confirming limits protect capacity without blocking approved workflows.

### S-02 — API-wide company/store IDOR isolation

- **Original severity:** High until verified.
- **Validated severity:** High release gate, exploitability unknown.
- **Status:** NOT VERIFIED.
- **Exact files:** API view/service/permission modules across backend; particularly company/store scoped endpoints. Full route inventory required.
- **Relevant code:** Company/store permission checks and queryset scoping throughout APIs.
- **Technical evidence:** The audit did not dynamically test two-company/store isolation for all read, write, export, and document-download paths. Static examples of scoped checks exist, but do not prove every endpoint is protected. No cross-tenant vulnerability was confirmed in this review.
- **Business impact:** If any endpoint accepts an unscoped foreign object identifier, data disclosure or unauthorized modification could cross organizations/stores.
- **Root cause:** No complete adversarial authorization matrix with current execution evidence was supplied.
- **Recommended solution:** Maintain a route-to-scope inventory and enforce server-side queryset scoping and action permissions regardless of hidden UI controls.
- **Dependencies:** Organization/store role matrix and test identities in isolated staging.
- **Regression risks:** Overly broad access after fixing false denials; missed nested objects/download/export routes.
- **Verification test required:** Automated negative-ID tests for each read/write/export/document endpoint across users with disjoint company/store access, plus positive tests for authorized scopes.

### S-03 — Loopback Tally connection / network exposure assumptions

- **Original severity:** Medium.
- **Validated severity:** Covered by B-02; Medium conditional network/deployment risk.
- **Status:** PARTIALLY CONFIRMED.
- **Exact files:** `backend/apps/bmr/tally_sales.py`; Tally deployment/connector documents.
- **Relevant code:** HTTP adapter.
- **Technical evidence:** Localhost connection is confirmed. Whether the Tally port is exposed, isolated, or reached only on a trusted host is deployment evidence unavailable here. No public port-forwarding issue was established.
- **Business impact:** Same as B-02, plus unsafe network exposure if the port is made public to compensate.
- **Root cause:** Deployment connectivity and trust boundary are not evidenced in source.
- **Recommended solution:** Treat 9000 as trusted-host-only; validate network controls and use an authenticated outbound connector for remote topology.
- **Dependencies:** B-02 deployment choice.
- **Regression risks:** See B-02.
- **Verification test required:** Deployment network scan/config review and connector security tests; do not test against production Tally.

### S-04 — Console-only application logging in repository settings

- **Original severity:** Medium.
- **Validated severity:** Low/Medium, dependent on host log collection and retention.
- **Status:** PARTIALLY CONFIRMED.
- **Exact files:** `backend/config/settings/base.py`; deployment infrastructure not supplied.
- **Relevant code:** `LOGGING` configuration.
- **Technical evidence:** Django config defines a console stream handler and comments that rotating file handlers are not configured. This establishes app-level handler choice, not whether container/platform logs are centrally collected or retained.
- **Business impact:** Without deployment log aggregation/alerts, diagnosing failed jobs or security/accounting events becomes slower. Console logging alone may be acceptable in a platform that captures stdout with retention.
- **Root cause:** Operational log pipeline is outside the reviewed repository evidence.
- **Recommended solution:** Confirm deployment capture, redaction, retention, access control, correlation IDs, alerting, and audit record retention. Avoid logging bill contents or tokens.
- **Dependencies:** Hosting platform and privacy/retention requirements.
- **Regression risks:** Sensitive personal/accounting data leaking through richer logs; excessive storage/cost.
- **Verification test required:** Staging log delivery/retention/alert exercise and redaction tests.

### S-05 — Security, backup/restore, and regulated-use qualification evidence

- **Original severity:** High for regulated use.
- **Validated severity:** High release gate for regulated/unsupervised production; current evidence status unknown.
- **Status:** NOT VERIFIED.
- **Exact files/evidence:** `backend/config/settings/production.py`; audit/backup/security procedures and execution artifacts were not supplied.
- **Relevant code:** Production HTTPS/security settings are source-visible; security review, restore, incident, and qualification evidence are operational/process artifacts.
- **Technical evidence:** Source enforces explicit hosts, secure cookies, HTTPS redirect, HSTS, and explicit HTTPS origins. The audit did not have evidence of a completed security assessment, witnessed restore, incident response exercise, validated audit-log access model, or formal computer-system validation. Lack of evidence here is not proof that an organization has not performed them elsewhere.
- **Business impact:** For regulated operations, absence of controlled validation and recovery evidence can prevent release approval and make incident/data-integrity response unreliable.
- **Root cause:** Release package and external operational evidence were not part of the inspected repository/session.
- **Recommended solution:** Obtain controlled evidence from responsible owners; map requirements/SOPs to risk-based validation, restore, security, and incident exercises before regulated production.
- **Dependencies:** Quality, IT/security, operations, and business owners.
- **Regression risks:** Treating code controls as qualification evidence; incomplete recovery scope; validation documents falling out of sync with releases.
- **Verification test required:** Approved qualification traceability and witnessed restore/recovery/security exercises, reviewed by the responsible quality/security roles.

### F-01 — Frontend lint command exits nonzero

- **Original severity:** Audit calls this a lint blocker; no explicit severity table entry.
- **Validated severity:** Medium CI/release-quality blocker; low direct runtime risk from the inspected line.
- **Status:** PARTIALLY CONFIRMED.
- **Exact files:** `frontend-junior/src/context/PageAccessContext.jsx`; `verify_lint.txt` (older run); audit report’s December lint result.
- **Relevant code:** `usePageAccessFallback()` and `usePageAccess()`.
- **Technical evidence:** `usePageAccess()` conditionally invokes `usePageAccessFallback()` when context is absent. The fallback function is named like a hook but contains no React hook calls. This pattern triggers `rules-of-hooks` lint because the helper may be called conditionally, but the inspected helper does not itself cause hook call-order mismatch. The audit reports December lint exited 1 with 1 error/480 warnings. Preserved lint artifact is dated November and does not independently verify the current count or line number.
- **Business impact:** Lint CI/release gate fails and makes true hook issues harder to distinguish from naming/pattern violations. No runtime crash from this helper was shown.
- **Root cause:** A plain context fallback value is named and called as a hook.
- **Recommended solution:** Make it a plain helper (or make context usage unconditional and provider mandatory); prefer failing closed if access context is unavailable.
- **Dependencies:** Page-access provider contract and component test setup.
- **Regression risks:** Screens/tests rendered outside provider may change behavior; avoid widening UI permissions accidentally.
- **Verification test required:** Current lint CI pass and tests for provider-present, provider-absent, signed-out, and access-denied states; backend authorization remains the authority.

### F-02 — Frontend suite reported one timeout among 341 tests

- **Original severity:** One timeout; isolated rerun passed, as described by audit.
- **Validated severity:** Low/Medium reliability concern; not a confirmed functional defect.
- **Status:** PARTIALLY CONFIRMED.
- **Exact files:** `frontend-junior/src/features/inventory/tabs/ControlSampleRegisterTab.test.jsx`; audit report; existing logs are not matching current run.
- **Relevant code:** Timed test and its asynchronous setup/waits.
- **Technical evidence:** The audit reports 340/341 passed with one 5-second timeout and an immediate isolated 2/2 pass. But the preserved `_audit_frontend_tests.log` and `_audit_frontend_tests2.log` are October logs for the older `frontend` tree (200 tests), and November `verify_tests.txt` also reports a different tree/test count. Thus the December totals and isolated rerun are report assertions, not independently reproducible artifacts available in the workspace. No December failure log was found during this read-only review.
- **Business impact:** Potentially flaky CI can obscure real regressions or delay releases. A single timeout does not establish a product defect.
- **Root cause:** Unknown until the current test's async waits and suite-level contention are inspected under a reproducible current CI run.
- **Recommended solution:** Preserve JUnit/console artifacts and diagnose why the full suite exceeds timeout; use deterministic waits/mocks rather than merely raising timeout.
- **Dependencies:** Stable CI worker/resource configuration.
- **Regression risks:** Over-mocking can remove meaningful integration behavior; bigger timeout can mask hangs.
- **Verification test required:** Repeated full current suite in the same CI profile with artifacts; isolated and full-suite reproduction; document whether timeout is environmental or test logic.

### F-03 — Production frontend entry bundle is large

- **Original severity:** Performance/scalability concern; no explicit numeric severity.
- **Validated severity:** Medium user-experience/performance concern; not a backend concurrency issue.
- **Status:** PARTIALLY CONFIRMED.
- **Exact files:** `frontend-junior/src/routes/AppRoutes.jsx`; Vite configuration and audited build artifact.
- **Relevant code:** Route imports and production build configuration.
- **Technical evidence:** Audit reports main entry JS 2,656.93 kB (547.23 kB gzip) and CSS 582.99 kB (93.93 kB gzip), plus ineffective dynamic import. The preserved November `verify_build.txt` is an older build and reports a different bundle (e.g., CSS 130.46 kB), so it does not corroborate the December numbers. Build result itself is report evidence only in this validation.
- **Business impact:** Slower initial load and update cost, especially on low-end devices/slow networks; no capacity threshold or user timing evidence was supplied.
- **Root cause:** Insufficient route-level splitting and shared/static imports; build tooling flags duplicate esbuild/OXC settings.
- **Recommended solution:** Measure browser startup, then lazy-load major routes and heavy print/PDF packages, remove duplicate imports and add bundle budgets.
- **Dependencies:** Route/navigation contract and build CI baseline.
- **Regression risks:** Lazy import chunk failures/offline behavior; CSS ordering changes; print layout regressions.
- **Verification test required:** Build artifact comparison plus browser performance measurements on agreed device/network profiles and route/print smoke tests.

### F-04 — Invoice page selector returns fresh array; table markup warning

- **Original severity:** Low frontend warnings.
- **Validated severity:** Low.
- **Status:** CONFIRMED.
- **Exact files:** `frontend-junior/src/features/invoice/InvoiceViewPage.jsx`.
- **Relevant code:** Selector near line 1000; invoice table `<colgroup>` near lines 212–225.
- **Technical evidence:** `useSelector` creates a new concatenated products array on every selector call, which can trigger React-Redux unstable-selector warnings and unnecessary rerenders. `<col>` lines appear indented with JSX whitespace/newlines inside `<colgroup>`; the audit reports the resulting whitespace warning. No misrender or broken invoice was established.
- **Business impact:** Extra rerenders can make invoice editing less responsive; invalid/ignored whitespace in table structure may produce console warnings, not a demonstrated accounting error.
- **Root cause:** Derived selector is not memoized; table children include formatting whitespace.
- **Recommended solution:** Use memoized selector or derive from stable slices; keep `<colgroup>` children structurally clean.
- **Dependencies:** None beyond existing invoice tests.
- **Regression risks:** Stale memoized values if dependencies are incomplete; print column widths shifting.
- **Verification test required:** Selector stability/render-count assertion and invoice browser/print visual regression.

### F-05 — Browser Redux/localStorage duplicates business-state persistence

- **Original severity:** Medium P0 roadmap item.
- **Validated severity:** High for any authoritative transactional entities found to be client-only; current module-by-module scope not proven.
- **Status:** PARTIALLY CONFIRMED.
- **Exact files:** `frontend-junior/src/store/persistence.js`; `frontend-junior/src/store/store.js`; individual feature services and API endpoints.
- **Relevant code:** `loadPersistedERPState()`, `savePersistedERPState()`, `buildInitialERPState()`.
- **Technical evidence:** Whole Redux ERP state is serialized to `localStorage` under `cmhp_erp_state_v5`; rehydration also inserts seed data for empty arrays and partitions company-specific slices. This establishes a local persistence plane. It does not, by itself, prove every saved entity remains authoritative or unsynchronized; APIs exist for many server-backed modules. The audit correctly identifies the need for an entity-level source-of-truth map.
- **Business impact:** If shared stock, invoice, approval, or QC records are read/written only in browser state, users/devices can diverge and data may not be centrally backed up. Extent is not established from persistence code alone.
- **Root cause:** Prototype/offline state persistence coexists with server-backed APIs and seeded client data.
- **Recommended solution:** Map each entity's create/read/update/delete authority. Retain only cache/preferences/drafts locally; use server response as authority for shared transactional data and make demo/sample state explicit.
- **Dependencies:** API coverage, offline support policy, migration/data ownership plan.
- **Regression risks:** Lost local work, duplicate migration/import, cross-company leakage on shared browser, offline editing conflicts.
- **Verification test required:** Two-browser/two-user/company-switch persistence and conflict tests per entity; server restart/re-login data reconciliation.

### E-01 — PostgreSQL was unavailable for this audit's local inspection

- **Original severity:** Environment evidence limitation; no severity assigned.
- **Validated severity:** High evidence gap for release decisions; no database defect inferred.
- **Status:** CONFIRMED for the audit machine/time; NOT VERIFIED for any deployment database.
- **Exact files/evidence:** `backend/config/settings/base.py`; audit report’s catalog-query/listener check.
- **Relevant code:** PostgreSQL `DATABASES` settings.
- **Technical evidence:** Audit identifies local `cmhp_new_dev` at `127.0.0.1:5432` and reports no local listener; its read-only catalog query did not complete and was stopped. This review did not attempt a connection or inspect data. It cannot establish live schema/index state, migration parity, query plans, backup health, or production database availability.
- **Business impact:** Database-backed workflow, index, migration, performance, and recovery claims remain unvalidated against a running PostgreSQL instance.
- **Root cause:** PostgreSQL test/staging service was not available to the audit session.
- **Recommended solution:** Provide a disposable sanitized staging database; verify migration state/schema and critical query plans without using customer production data.
- **Dependencies:** Staging provisioning, access approval, data sanitization.
- **Regression risks:** Accidentally pointing test tools at development or production DB; exposing customer data in the audit environment.
- **Verification test required:** Read-only schema/migration comparison, isolated backend tests, representative `EXPLAIN` plans, and a separately approved backup/restore exercise.

### E-02 — Load testing was not executed

- **Original severity:** No measured load results; scale not demonstrated.
- **Validated severity:** High evidence gap before scale claims; no demonstrated capacity failure.
- **Status:** CONFIRMED as “not run” in the audit; capacity NOT VERIFIED.
- **Exact files/evidence:** Audit report, section 8 and test evidence table; no load-test result artifact identified.
- **Relevant code:** OCR, Tally transport, database connection settings, list/report endpoints.
- **Technical evidence:** The report explicitly says no 50/100/250/500/1,000-user load run and no latency, throughput, error, resource, connection, lock-wait, or slow-query metrics. This validation performed no load test.
- **Business impact:** No defensible concurrency or scale commitment can be made from current evidence. The source bottlenecks in B-03 are risk indicators, not substitutes for measurements.
- **Root cause:** No dedicated load environment/profile was provided.
- **Recommended solution:** Define representative user journeys and target SLA first; load test sanitized staging with monitoring and controlled data volume.
- **Dependencies:** PostgreSQL staging (E-01), production-like deployment, instrumentation, data set, privacy-safe test accounts.
- **Regression risks:** Load test can overload shared services or create test financial records if environment boundaries are weak.
- **Verification test required:** Approved isolated load run recording P50/P95/P99, throughput/errors, CPU/RAM, DB connections/locks/query time, OCR queue, and Tally dependency latency. Do not claim passed until executed.

### E-03 — Stale README and unusually dirty working tree

- **Original severity:** Confirmed limitation / release caution.
- **Validated severity:** Medium release/process risk; no source runtime defect established.
- **Status:** PARTIALLY CONFIRMED.
- **Exact files/evidence:** `README.md`; Git status described in audit; current workspace contains many audit artifacts and existing changes.
- **Relevant code:** Project status/onboarding documentation and repository state.
- **Technical evidence:** Audit states README still says “Task 01 only” despite broad implemented modules and reports extensive staged/unstaged/untracked changes. Workspace inspection confirms many archived artifacts and audit files exist, but this validation did not inspect or classify every Git change and did not modify any. The full accuracy of README wording is not independently line-validated here.
- **Business impact:** Onboarding and release packaging can use stale assumptions; unreviewed pre-existing changes may be accidentally included or omitted.
- **Root cause:** Documentation/repository housekeeping lag and broad working-tree accumulation.
- **Recommended solution:** Before release, review `git status` and diffs with owner, explicitly select intended files, update authoritative README, and move generated/backup artifacts under a governed archive policy.
- **Dependencies:** Repository owner decision about what changes are intended.
- **Regression risks:** Deleting user data/artifacts or excluding code relied upon by the application.
- **Verification test required:** Owner-reviewed diff manifest and clean release commit/build provenance; do not clean/reset the current tree without authorization.

### E-04 — Compliance and platform maturity claims are not independently evidenced

- **Original severity:** High for regulated use / infrastructure unknown.
- **Validated severity:** High release gate for regulated production; unknown for non-regulated deployment.
- **Status:** NOT VERIFIED.
- **Exact files/evidence:** `backend/config/settings/production.py`; external deployment, CI, monitoring, backup, validation and SOP artifacts not supplied.
- **Relevant code:** Production secure defaults are source-visible, but platform/service configuration is outside repo evidence.
- **Technical evidence:** The audit did not find checked-in CI/orchestration/monitoring/restore execution evidence and explicitly states external infrastructure may exist. Source-level controls do not prove deployed behavior or GMP/WHO compliance.
- **Business impact:** Without operational and validation evidence, recovery, monitoring, controlled changes, role separation and regulatory fitness cannot be asserted.
- **Root cause:** Audit scope had no controlled release evidence package.
- **Recommended solution:** Gather evidence from deployment, security, quality, and operations owners; map claims to approved SOPs, requirements and executed tests.
- **Dependencies:** Applicable compliance scope and system owner decisions.
- **Regression risks:** Mistaking documentation for execution evidence; asserting compliance based solely on source code.
- **Verification test required:** Controlled review of deployment configuration, restore/incident exercises, access/log retention, and approved risk-based validation package.

## Explicit review of the seven highlighted concerns

| Concern | Validation outcome |
|---|---|
| Purchase voucher posting disabled | **Confirmed**, but only production-mode scanned purchase export; educational posting remains explicitly available behind test-company/admin gates. Intentional fail-closed behavior pending policy. |
| OCR synchronous | **Confirmed**: inline in two request handlers, under process-global lock. Severity reduced to Medium until measured. |
| GST frontend/backend | **Confirmed policy mismatch**: UI claims zero-GST-only; backend does not enforce that in the educational route. **No arithmetic mismatch demonstrated** for accepted decimal precision/rounding. |
| Frontend lint | **Partially confirmed**: source has conditional call to a hook-named helper, but helper has no hooks. Current December lint totals not independently corroborated by preserved artifacts. |
| Frontend timeout, 341 tests | **Partially confirmed**: audit describes it, but the stored logs are from October/November older frontend with 200 tests. No rerun was performed. Treat as an audit-reported flake pending current-run artifacts. |
| PostgreSQL unavailable | **Confirmed at local audit host/configured port as reported**, not evidence that deployment PostgreSQL is unavailable or broken. No live database health/schema claim is made. |
| Load testing not executed | **Confirmed as audit boundary**. Capacity is unknown; no “passed” result exists. |

## Newly discovered issue

### N-01 — Page-access fallback is permissive if provider is missing

- **Original severity:** Not listed.
- **Validated severity:** Low/Medium UI defense-in-depth issue; not a server-side authorization bypass.
- **Status:** CONFIRMED implementation; impact conditional and unverified.
- **Exact files:** `frontend-junior/src/context/PageAccessContext.jsx`; `frontend-junior/src/App.jsx`; `frontend-junior/src/routes/ProtectedRoute.jsx`.
- **Relevant code:** `usePageAccessFallback()` and `usePageAccess()`.
- **Technical evidence:** When there is no stored user, fallback returns `canView`, `canEdit`, `canAnyView`, and `canAnyEdit` functions that return `true`. `usePageAccess()` uses this fallback when React context is absent. The normal `App` tree wraps routes in `PageAccessProvider`, and backend permissions remain authoritative, so no direct API access is established. But a future component tree omission could expose UI actions/routes until a server denial arrives.
- **Business impact:** Access-controlled controls may appear if provider context is accidentally absent; backend should still reject unauthorized requests.
- **Root cause:** Fail-open UI fallback used to support context-free rendering.
- **Recommended solution:** Make provider required in app routes and fail closed in fallback, especially for unauthenticated/unknown user.
- **Dependencies:** Existing component test setup and provider contract.
- **Regression risks:** Standalone pages/tests relying on permissive fallback may need explicit mock context; avoid changing backend role semantics.
- **Verification test required:** Render protected screens with provider omitted, unauthenticated storage, missing page-access response, and restricted role; assert no protected control/action is enabled; verify corresponding API denies.

## Severity corrections and dependencies

1. **Production purchase is unavailable (B-01)** and is dependent on approved finance policy, not a simple code patch. Keep it closed while policy is unresolved.
2. **Educational backend policy bypasses the UI’s zero-GST restriction (B-04)**. This is the clearest near-term preventable posting risk; it is test-company scoped, but must be clarified before further demos.
3. **Tenant isolation (S-02)** is the highest unverified security risk. B-01, B-04, B-02 do not replace API-wide company/store isolation validation.
4. **Tally topology (B-02/S-03)** depends on actual hosting. Do not implement a cloud agent until the supported customer deployment model is chosen.
5. **OCR bottleneck (B-03/S-01)** depends on measured load; workerization depends on storage, queue, and privacy requirements.
6. **Frontend lint/test/build observations (F-01..F-03)** have artifact-age caveats. Capture current CI logs before prioritizing exact counts or bundle-size budgets.
7. **PostgreSQL/load/compliance gaps (B-07, E-01, E-02, S-05, E-04)** are coupled: isolated staging and deployment instrumentation are prerequisites to meaningful database, workflow, load, and recovery evidence.

## Corrected priority order

This order separates product blockers from verified defects and evidence gaps:

1. **P0 — Maintain purchase posting gate; get written accounting approval before enabling** (B-01). This is a production capability blocker, not permission to bypass the gate.
2. **P0 — Enforce one educational posting policy server-side** (B-04), including taxable/example constraints if zero-GST-only is the intended demo policy.
3. **P0 — Execute company/store isolation matrix in isolated staging** (S-02). Treat as a release gate because high-impact failure is possible but not established.
4. **P0 — Establish production/test boundaries and release evidence** (E-01, E-04, S-05); prove test tooling cannot point at client production data.
5. **P1 — Confirm Tally hosting topology and supported connector** (B-02/S-03); only then implement connector architecture if necessary.
6. **P1 — Establish current backend/frontend CI evidence** (B-07, F-01, F-02); fix lint and diagnose timeout with reproducible logs.
7. **P1 — Measure OCR and API load; add bounded async OCR only if needed** (B-03/S-01/E-02).
8. **P1 — Reduce invoice/frontend selector warnings and measure bundle impact** (F-03/F-04).
9. **P2 — Map client persistence ownership and reconcile shared business entities** (F-05).
10. **P2 — Close telemetry, backup/restore, route alias, and documentation gaps** (S-04, B-06, E-03).
11. **P3 — Multi-country/high-scale design only after requirements and capacity measurements.**

## P0 remediation plan (approval and implementation remain pending)

1. **Freeze unsafe ambiguity:** retain the production purchase block; document that the educational test company is the only scanner purchase-posting target until approved otherwise.
2. **Decide the demo policy:** finance/product owner specifies whether demo supports only the zero-GST sample or mapped GST examples. Enforce this on the backend, return structured rejection reasons, and make UI help match.
3. **Create an authorization matrix:** users × companies × stores × actions (read, draft, approve, post, export, download); run negative ID tests for guessed IDs and nested resources in an isolated DB.
4. **Define a safe evidence environment:** disposable PostgreSQL, synthetic/anonymized test data, separate test Tally company, no production credentials, audited test cleanup.
5. **Release evidence gates:** current backend and frontend test artifacts, migration/schema comparison, tax/voucher reconciliation, and approved security/quality evidence before unsupervised accounting use.

No item above has been implemented as part of this validation.

## Recommended implementation sequence after approval

1. Approve the policy and environment decisions first (purchase posting, educational demo rules, Tally topology, regulated scope).
2. Add/execute API authorization and educational-policy tests in disposable PostgreSQL; close any discovered access-control defects before feature work.
3. Capture fresh CI artifacts and address frontend lint plus the reproduced flaky test.
4. Verify Tally path in its selected topology; implement a local connector only if remote-to-client Tally is a requirement.
5. Measure synchronous OCR and representative workloads; add a bounded queue where evidence supports it.
6. Clarify localStorage/cache boundaries and migrate shared entities in small, tested modules.
7. Optimize bundle/selector/table warnings and establish performance budgets from measured client targets.
8. Complete operational restore, telemetry, route/docs, and regulated validation workstreams.

## Exact files likely to change in the next implementation phase

These are expected candidates, not changes made by this review. Final scope depends on approved policy and test results.

| Workstream | Expected files |
|---|---|
| Educational scan/post policy | `backend/apps/bmr/scanned_invoices.py`; `backend/apps/bmr/tally_education.py`; `frontend-junior/src/features/invoice/BillScanner.jsx`; `backend/tests/test_invoice_scanner.py`; `backend/tests/test_tally_education.py`; `frontend-junior/src/features/invoice/BillScanner.test.jsx` |
| Purchase policy (only after written approval) | `backend/apps/bmr/scanned_invoices.py`; `backend/apps/bmr/tally_views.py` or a dedicated policy module; `backend/apps/bmr/tally_policy.py`; `backend/config/settings/base.py`/environment policy only if justified; purchase/Tally tests. Do not enable via settings alone. |
| Tenant isolation evidence/fixes | Relevant company/store-scoped backend views, queryset/service modules, permission helpers, and corresponding `backend/tests/` authorization tests selected from a canonical API inventory. |
| Tally remote connector (if required) | `backend/apps/bmr/tally_sales.py`; `backend/apps/bmr/tally_views.py`; new connector client/service and tests; deployment/secret/observability configuration and documentation. |
| OCR worker (only after measurement) | `backend/apps/bmr/invoice_ocr.py`; `backend/apps/bmr/scanned_invoices.py`; `backend/apps/bmr/tally_education.py`; job model/migration; queue/worker configuration; `frontend-junior/src/features/invoice/BillScanner.jsx`; OCR/job tests. |
| Lint/access fallback | `frontend-junior/src/context/PageAccessContext.jsx`; `frontend-junior/src/routes/ProtectedRoute.jsx`; context and page-access tests. |
| Frontend timeout | `frontend-junior/src/features/inventory/tabs/ControlSampleRegisterTab.test.jsx` and only the production component/service code implicated by a reproduced failure. |
| Bundle/selector/markup | `frontend-junior/src/routes/AppRoutes.jsx`; Vite config; invoice imports; `frontend-junior/src/features/invoice/InvoiceViewPage.jsx`; bundle and print/browser tests. |
| Client-state authority | `frontend-junior/src/store/persistence.js`; `frontend-junior/src/store/store.js`; `frontend-junior/src/store/erpSlice.js`; module-specific backend API/services/tests after entity ownership mapping. |
| Operational evidence | CI workflow/configuration, deployment/monitoring/backup documentation and scripts, plus no app files unless gaps are confirmed. These infrastructure artifacts were not located/validated as part of this source-focused pass. |

## Final assessment

The audit is directionally sound: the code is a prototype/controlled-pilot ERP, not yet supported by the evidence needed for broad production or enterprise-scale claims. The strongest confirmed implementation concerns are the intentional production purchase block, educational UI/backend policy mismatch, synchronous locked OCR, narrow supported sales mapping, and lint pattern. The highest-impact issues—API-wide tenant isolation, production database/restore integrity, real deployment topology, and regulated validation—remain **unverified** and should be release gates rather than described as confirmed bugs.

No application, test, database, or configuration files were modified. This report is the only deliverable from Phase 1. Implementation is not started; the next phase should begin only after explicit approval.
