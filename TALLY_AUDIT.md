# CMHP Tally audit | 16 December 2026

**NOT READY for a real customer pilot.** Baseline before remediation. Paths relative to backend/apps/bmr unless noted. Current working tree includes pre-existing changes. No production DB or Tally requests. No visible Tally process or listener on 9000 at inspection. No inference about remote installations.

## 1–4 Discovery, architecture, backend and XML
TALLY-ERP-SETUP.md targets ERP 9. Prime compatibility remains external. [Tally XML documentation](https://help.tallysolutions.com/xml-integration/) describes the HTTP gateway. backend/config/settings/base.py:25–27 loads port, sales JSON and purchase user JSON. local.py:9 enables local samples with DEBUG. models.py:9–35 and migrations 0009/0010 define company mapping (unique destination) and scan (unique company/fingerprint). Mapping overrides environment. No separate serializer, queue, scheduled sync or Redux sync store identified.

frontend-junior/src/features/invoice/Invoice.jsx:932 → TallySales / TallySettings and BillScanner → Axios company routes in urls.py → tally_views.py TallySettingsView (superuser, version check, ledger options, operator confirmation), TallySalesView (authenticated invoice edit + company + mapped operator), scanned_invoices.py ScanView (OCR → reviewed draft → validate → accounting). Signed 180 second previews → preflight → company row lock, mapping recheck, durable AuditLog claim → publish outside transaction → verify_existing → posted event. Scan locks versioned draft too. No automatic resend. Failed verification leaves claim and Check Tally or Posting, including crash windows. Scan administrator reconcile reads back. Dispatch needs manual Day Book review.

tally_sales.py:19–75 send/collection uses fixed server loopback, default 9000, 8s socket timeout, 4MB response cap, XML escaping via ElementTree, rejects non-200, markup declarations and NUL. FY April–March reads split oversized collections recursively. No selectable host or direct LAN/cloud path. No Tally credentials or transport authentication. Cloud loopback reaches the server only. Use tenant-bound outbound mTLS agent with authenticated jobs, replay protection, audited key rotation and local-only Tally or private VPN with restricted forwarding. Never publicly expose 9000. Restrict local processes and audit/scan data access. Disable DEBUG outside QA. Confirm effective environment mappings are unique across tenants including DB overrides. No secrets printed. No offensive probing.

## 5–8 Accounting, GST, pharma and duplication
preflight checks existing exact names and immediate groups only. Party Debtors/Creditors, Sales/Purchase Accounts, Duties & Taxes, packing income and round-off indirect income/expenses. No master writes, opening balances, address, country, GST status or parent-chain checks. Cash/bank, freight and discount ledgers unsupported. No duplicate master creation path.

voucher emits Create, accounting view, date, reference, party and signed ledger rows. Tally assigns number. Scans add truncated narration, ordinary dispatch has none. No stock, HSN/SAC, item quantity/unit/rate allocations, bill tracking, cost centres or statutory GST submission. Sales debit customer, credit sales/tax, reverse for purchases. Dispatch blocks explicit IGST, discount, cess and separate freight, allows packing and residual rounding within ₹0.50. Scan uses tax-exclusive gross less percentage discount per line, combined tax split once or IGST, ₹1 explicit rounding. Zero tax does not distinguish exempt/export. Inclusive pricing, post-tax discounts, taxable freight and export classification unverified. No returns, payment, receipt, contra, journal or debit/credit note API. Unsupported kinds tested as rejected. No ledger creation tests applicable.

snapshot:53 requires one completed dispatch revision, shipment/order link and DISPATCHED order. Non-test scanned sales also match party/date/total and role amounts. No direct stock ledger, batch, RM, FG, manufacturing, GMP, QA/QC or approval writes found. Purchase scan uses operator allowlist without PO/GRN match. No reversal or ongoing correction sync. Claims scope company/FY/reference across sales paths and supplier for purchases. Multiple users share company lock. External writers remain outside lock. Preserve uncertain claims. Add unique immutable destination/type/FY/reference/supplier identity, source revision hash, attempts and audited reconciliation transitions before allowing controlled retry.

## 9–10 Findings and UI
Each row includes reproduction, cause, impact and remedy. Line numbers refer to baseline.
|ID / severity / priority|Module and function|Reproduction → cause and impact → remedy|
|---|---|---|
|01 Critical P0|tally_sales.py:211–234 publish/verify_existing, scanned_invoices.py:295 ScanView.post|Return correct header with 8/10 tax instead of 9/9. Header-only check marks wrong books verified. Fetch signed entries, compare exact multiset including original claim on reconciliation, block incomplete data.|
|02 High P0|tally_sales.py:211 publish|Return CREATED 1 ERRORS 0 plus ALTERED 1 or STATUS 0. Partial counter check proceeds to verification. Reject conflicting results and preserve claim.|
|03 High P1|tally_sales.py:91 invoice|Two ₹50 lines with 18/0 and 0/18 pass aggregate equality. Invalid line splits hidden. Require rate equality per line.|
|04 High P1|scanned_invoices.py:42 validate, tally_sales.py:160 preflight|Use 15 arbitrary letters or swap tax ledgers within Duties & Taxes. Format/group alone cannot establish registration, jurisdiction or tax nature. Require accountant-approved master identities and classification validation before enabling.|
|05 High P0 conditional|scanned_invoices.py:129 accounting|Allowlisted user previews independent supplier bill without GRN. No procurement match. If purchase approval required, unapproved liability possible. Keep purchase allowlist empty until approved source linkage or independent authorization.|
|06 High P1|tally_views.py:123–157 post, scanned_invoices.py:203 transfer|Change eligibility after preflight or cancel after posting. Only mapping/claims rechecked for dispatch. No reversal workflow. Coordinate source locks with cancellation and route corrections to reviewed adjustment queue. Race not executed.|
|07 Medium P2|tally_views.py:157 post, scanned_invoices.py:243 transfer|Simulate timeout or LINEERROR. Generic uncertainty hides cause. Keep lockout, record sanitized failure category and correlation ID, expose read-only dispatch reconciliation and distinguish rejection from uncertainty.|
|08 Medium P2|frontend-junior/src/features/invoice/TallySales.jsx:48 act|Resolve post with empty object. UI says confirmed with undefined number. Require nonblank voucher evidence.|
|09 Low P3|scanned_invoices.py:269 ScanView.get, BillScanner.jsx:264 history|Save 101 drafts. Oldest unavailable in latest 100. Add paged status/reference search and mapped admin reconciliation control.|
|10 Medium P1|tally_sales.py:19 send|Configure port 65536. Invalid port can raise outside error handling. Validate integer range before connecting.|
|11 High P0 conditional|tally_views.py:74 access, models.py:26 TallyMapping|Configure same destination via environment for two ERP companies. DB uniqueness cannot cover fallback. Independent claims may hit same books. Validate all effective mappings at deployment and before writes.|

Settings modal handles loading, refresh, disable and errors. Sales filters completed sheets, checks connection, previews then confirms. Scanner has verification checkbox, busy controls and history refresh after uncertainty. No safe automatic retry. UI guards alone cannot serialize requests.

## 11–12 Evidence and decision
Baseline 27 methods including 15 Django on disposable PostgreSQL 18, 6 Vitest and 6 new Django methods. 24 passed, 3 failed (4 failing assertions including two subtests), 0 blocked in automated set. Tests in backend/tests/test_{tally_sales,invoice_scanner,tally_audit}.py and TallySales/BillScanner.test.jsx. Mock transport includes refused, timeout, malformed, empty, HTTP error, forbidden declaration, missing/multiple companies and missing ledger.

Mock reconciliation for A&1 dated 2026-04-01, voucher 6. ERP and mock each one sale ₹118, taxable ₹100, party −118, discount and rounding zero. CGST 9 vs 8 (−1), SGST 9 vs 10 (+1), IGST zero, net zero both. Purchase INV-101 QA-1 one ₹5000 purchase and zero GST, outbound +5000/−5000, original mock returned header only. No actual customer balances available.

Blocked external suites (3) Prime isolated test-company XML/numbering and cancellation, network LAN/VPN/firewall recovery, independent Day Book and closing balances. Not tested at baseline (4 suites) worker concurrency, cross-company mapping collisions, full browser role matrix, post-dispatch changes. Before pilot test real Prime exports in an isolated dummy company including signs, nested entries and cancellation flags, simulate lost reply, reconcile each reference and period totals, obtain accountant approval. Never clear claims based on missing response.

## Remediation and residual risk

12 High P0, discovered after baseline. backend/apps/bmr/scanned_invoices.py transfer at baseline 224 and 245. Run ScanRace.test_single_claim with both workers at preflight and an immediate mocked success. PostgreSQL raised a deadlock at commit while checking companies_company FOR KEY SHARE. A competing claim could hold the company FOR UPDATE and wait for the scan while finalization held the scan and needed the company FK check. This can leave a successful external import without local confirmation. Use FOR NO KEY UPDATE to serialize claim writers while allowing FK checks. Apply to both claim paths. The initial concurrency run had 23 passes and 1 error.

### Changed files and verification scope
- backend/apps/bmr/tally_sales.py — 01, 02, 03, 10. Preserve FY uniqueness check then ask for dated nested ledger entries. Require explicit non-cancellation, nonblank voucher number and equal signed ledger multisets. No automatic tax adjustment. Prime field selection and response conventions remain unverified. Missing evidence blocks confirmation after a possible import. Never resend.
- backend/apps/bmr/scanned_invoices.py — 01, 12. Retain original posting lines in the claim and require them on scan reconciliation even if settings change. This adds financial details to AuditLog. Restrict access. Older uncertain records require manual review. No migration or record backfill.
- backend/apps/bmr/tally_views.py — 11, 12. Reject conflicting DB and active fallback destination names on operator-enabled access. This is a runtime guard, not a global identity constraint. Concurrent remapping and aliases still need deployment controls. Admin settings remain accessible to resolve conflicts.
- frontend-junior/src/features/invoice/TallySales.jsx — 08. Treat a missing voucher number as unknown.
- backend/tests/test_tally_sales.py and backend/tests/test_invoice_scanner.py — updated successful XML fixtures to include cancellation and ledger evidence. Scan timeout reconciliation, collision and two-worker tests.
- backend/tests/test_tally_audit.py — transport, unsupported vouchers, company/ledger checks, GST, contradictory import, cancelled and partial read-back, period comparison.
- frontend-junior/src/features/invoice/TallySales.test.jsx — incomplete success response regression.
- backend/tally_reconcile.py — offline comparison only. TALLY_AUDIT.md is this report.

### Read-only reconciliation
From backend run python tally_reconcile.py erp.json tally.json on two independently normalized arrays scoped to the same company, currency and financial period. Each row needs kind (Sales or Purchase), reference, party, date, total, taxable, cgst, sgst, igst, discount, rounding and entries (ledger, signed amount). Use decimal strings, debit negative. Supply explicit zeros only when known. Exit 1 reports differences. The tool compares occurrence counts, gross and component totals by kind, exact references with date/party/allocations and net ledger movement. It cannot infer embedded discount, verify absolute closing balances without opening balances, or establish completeness of supplied files. It does not fetch live data. backend/tally_daybook_sample.xml contains two voucher tags and LEDGERENTRIES.LIST tags. It is not a matched ERP/Prime export pair.

### Release gates
Keep postings disabled for customer books. Resolve 04–07 and 09 with the finance and workflow owners. In particular, no evidence establishes a mandatory GRN for every expense. Do not silently change purchase authorization or post reversals. Obtain an approved purchase eligibility policy, freeze dispatch eligibility while posting, validate tax masters and place of supply, require reconciliation of changes, and review sensitive logs. Verify Prime XML in an isolated company before enabling any live operator. Run full ERP regression and role/browser coverage separately.

### Final targeted run
33 tests run, 33 passed, 0 failed, 0 blocked within the automated set. Django 26/26 on a fresh PostgreSQL 18 instance (manage.py test tests.test_tally_sales tests.test_invoice_scanner tests.test_tally_audit), Vitest 7/7 (vitest run TallySales BillScanner). ScanRace observed one 200, one 409, one mocked publish. Mismatched GST now blocked. Offline comparison detected both tax differences, both ledger movements and both unmatched document signatures. Three external suites still blocked. Full browser roles and lifecycle changes remain untested, concurrency and mapping collisions tested only in the specified cases. No production readiness claim.

## Phase 2 follow-up | 16 December 2026
The original findings above remain the historical baseline. This section supersedes earlier next steps where the controls have changed. See [remediation](TALLY_REMEDIATION.md), [Prime compatibility protocol](TALLY_PRIME_TEST_PLAN.md) and [cloud design](TALLY_CLOUD_AGENT_ARCHITECTURE.md).

|Finding|Current disposition|Evidence and outstanding condition|
|---|---|---|
|04|Restricted support|backend/apps/bmr/tally_policy.py:24–92 and tally_sales.preflight enforce finance policy and master identities. Obtain signed profiles, confirm actual master fields and statutory treatment. Unsupported supplies blocked.|
|05|Contained, authorization open|backend/apps/bmr/scanned_invoices.py accounting denies non-test purchases even when allowlisted. Waiting for approved purchase source and policy.|
|06|Controls implemented, operational verification open|tally_policy.source and tally_sync.publish lock and recheck live evidence. audit migration 0003 already prevents dispatch record changes. tally_history.describe flags changes on read. Two-person review records external finance tickets. No automatic changes in Tally.|
|07|Implemented for bridge errors|tally_sync.Diagnostics, publish and tally_sales.send report categories and trace identifiers. Durable claims survive ambiguous responses. A process crash can leave only the unverified claim.|
|09|Implemented|tally_history.History and TallyHistory.jsx provide scoped, paginated administrative review. ScanView and BillScanner page through older drafts.|

**NOT READY.** The setup guide's earlier purchase allowlist instructions are superseded by the non-test purchase block. No approved live configuration supplied. No customer data testing. No changes to earlier unresolved external verification requirements.

Final Phase 2 runs passed 94 Django and 13 Vitest tests, 107 total. All 12 real Prime cases remain blocked. See TALLY_REMEDIATION.md for initial failures, rerun settings and scope exclusions.

## Phase 3 | 16 December 2026
Customer edition clarified as Tally.ERP 9. Both ERP 9 and Prime installation records exist locally, but no running process, listener or confirmed safe company was available. Automatic startup could load existing accounts. No real XML calls or financial changes. 12 actual scenarios BLOCKED for each edition. Separate targeted PostgreSQL and mocked transport run passed 53/53. Six synthetic bills included a dropped response after mock import. No independent Day Book or finance approval. **NOT READY.**

See [execution report](TALLY_PRIME_EXECUTION_REPORT.md), [ERP 9 first runbook](TALLY_PRIME_TEST_PLAN.md), [reconciliation](TALLY_DAYBOOK_RECONCILIATION.md) and [agent implementation plan](TALLY_CLOUD_AGENT_IMPLEMENTATION_PLAN.md). The current release decision requires evidence on the customer's actual ERP 9 build. Prime results cannot substitute for that evidence.
