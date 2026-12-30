# Bug and risk register

14 December 2026 · CMHP · 505f560 · 25 findings

Paths starting with an app name are relative to backend/apps/. Other paths are relative to the project root unless specified. Reproduction procedures involving writes are for isolated synthetic QA only. Service probes establish service behavior, not an unauthenticated route. Each proposed control states the expected behavior. Risk refers to implementing the change. No fix is authorized by this report.

|ID|Severity|Finding|
|---|---|---|
|[DSP-01](#dsp-01)|Critical|Dispatch confirmation duplicates the same shipment|
|[FG-01](#fg-01)|Critical|Rejected batch posted from a draft manufacturing record|
|[QA-01](#qa-01)|Critical|Order release succeeds without a QC decision|
|[QA-02](#qa-02)|Critical|QC retest leaves downstream approvals valid|
|[INV-01](#inv-01)|Critical|Stock viewer can approve an incoming lot|
|[INV-02](#inv-02)|Critical|Missing lot status counts as available material|
|[INV-03](#inv-03)|Critical|Issue ledger lacks a source-lot and expiry control|
|[DSP-02](#dsp-02)|Critical|Dispatch evidence is not bound to the actual allocated lots|
|[DSP-03](#dsp-03)|High|Development dispatch contradicts the sales order|
|[COA-01](#coa-01)|High|Attachment approval bypasses canonical QA prerequisite|
|[BMR-01](#bmr-01)|High|Editable JSON BMR is not protected like structured BMR lines|
|[FIN-01](#fin-01)|High|Invoice rounding can erase the payable amount|
|[FIN-02](#fin-02)|High|Locked invoice can be replaced after dispatch|
|[DB-01](#db-01)|High|Runtime schema does not match the checkout|
|[SEC-01](#sec-01)|High|Pending migration converts scoped roles to global defaults|
|[SEC-02](#sec-02)|High|Database and media artifacts tracked in Git|
|[SEC-03](#sec-03)|High|Audit and inventory tables rely on application write discipline|
|[SEC-04](#sec-04)|Medium|Transport security depends on environment overrides|
|[PERF-01](#perf-01)|High|Concurrent searches exceed the one-second target|
|[PERF-02](#perf-02)|High|Live tracking loads the company history before filtering|
|[DB-02](#db-02)|Low|Legacy storage allocation is dominated by indexes|
|[TEST-01](#test-01)|Medium|Migration-dependent tests and old failures need separate baselines|
|[ARCH-01](#arch-01)|Medium|Client release identity is uncertain|
|[ARCH-02](#arch-02)|Medium|Shared handlers have overlapping URLs and interdependent modules|
|[QA-03](#qa-03)|High|Same operator can record QC and final QA approval|

## DSP-01

**Critical · Dispatch confirmation duplicates the same shipment**

**Business impact** — Duplicate shipment instructions and unreliable dispatch history. No physical shipment was attempted.

**Source** — bmr/views.py:1978 OrderDispatchConfirmActionView.post and bmr/models.py:323 DispatchRecord

**Evidence** — Synthetic. Ten synchronized calls returned HTTP 200 and produced ten DispatchRecord rows and ten confirmation audit rows for one order. The read and validation precede atomic() at line 2039. The development schema has no non-PK unique dispatch index.

**Reproduction** — Use tests/test_dispatch_invoice.py DispatchInvoicePostgreSQLTests.setUpTestData in isolated PostgreSQL. Synchronize ten workers with separate connections and call confirm() once each. Count records and audit events by company and order.

**Expected behavior and remedy** — Lock the canonical sales order before reading readiness. Revalidate all mutable prerequisites inside one transaction. Enforce one confirmation per shipment identity and return the existing result on retry. Require ten retries to produce one posting and one business event.

**Dependencies and implementation risk** — Sales, quality, inventory and existing document reconciliation. High risk if partial shipments are allowed. Define the shipment key first.

---

## FG-01

**Critical · Rejected batch posted from a draft manufacturing record**

**Business impact** — Unreleased goods can enter the finished inventory ledger. The test demonstrated posting, not physical distribution.

**Source** — quality/batch_quality_services.py:386 post_finished_goods_stock and :55 record_qc_decision

**Evidence** — Synthetic. QC REJECTED, QA APPROVED and packaging QA APPROVED persisted together. A draft BMR with verified_packed_quantity 50 produced 50 finished units. Service checks packaging flags, looks up a document by batch or fallback identifiers and accepts JSON without requiring a final signed revision. The API at quality/finished_goods_views.py:94 delegates to this service.

**Reproduction** — Build BatchQualityTestCase.setUp. Approve QC, QA and COA, finish packaging and approve it. Record a new QC rejection with the latest version. Save an is_draft BMRDocument for the batch with 50 packed units. Call the posting service with the current version. Inspect stock and fg_posted.

**Expected behavior and remedy** — Require an exact signed BMR revision linked to the plan, current positive QC, QA, COA and packaging decisions and reconciled consumption. Lock the release and document versions. Block draft, rejected, mismatched and superseded records independently.

**Dependencies and implementation risk** — QA-02, COA-01, BMR-01 and manufacturing sign-off. High risk because existing inventory may need controlled review.

---

## QA-01

**Critical · Order release succeeds without a QC decision**

**Business impact** — A release indicator can be recorded without affirmative QC. This alone does not satisfy every dispatch gate.

**Source** — bmr/views.py:535 ProductionOrderQaReleaseView.post and quality/batch_quality_services.py:93 record_qa_release

**Evidence** — Synthetic. A permitted operator posted an empty body for a numbered plan before case creation. HTTP 200 persisted RELEASED. Outcome defaults to release, the query uses first(), and the rejection check only runs if a QC decision exists. The batch service rejects absent QC.

**Reproduction** — Use BatchQualityTestCase.setUp before opening a case. POST {} to /api/v1/companies/{company}/production-statuses/{order}/qa-release/ as the QA operator. Read ProductionOrderStatus.qa_status.

**Expected behavior and remedy** — Require an explicit decision. Route all writes through one release service validating every applicable batch and latest decision under lock. No case, partial coverage or absent result must block release.

**Dependencies and implementation risk** — Batch identity, historical orders and React workflows. High risk of blocking legacy orders without a reviewed transition.

---

## QA-02

**Critical · QC retest leaves downstream approvals valid**

**Business impact** — Contradictory release signals can survive a failed retest.

**Source** — quality/batch_quality_services.py:55 record_qc_decision, :93 record_qa_release, :327 record_packaging_decision

**Evidence** — Synthetic. APPROVED QC followed by QA approval and a current-version QC rejection produced QC_REJECTED with QA still APPROVED. Packaging approval also survived in FG-01. A version check prevents stale writes but permits this sequential transition.

**Reproduction** — Use the same case and current versions for QC approval, QA approval, then QC rejection. Read case fields and decisions. Repeat after packaging approval.

**Expected behavior and remedy** — Use an explicit retest or recall transition. Preserve historical decisions, suspend downstream approvals and quarantine affected stock and allocations atomically. Require fresh independent authorization before resuming.

**Dependencies and implementation risk** — FG-01, DSP-02 and recall policy. High risk for batches already shipped.

---

## INV-01

**Critical · Stock viewer can approve an incoming lot**

**Business impact** — Raw or packaging material becomes eligible without demonstrated QC authorization or evidence.

**Source** — stock_movements/views.py:895 LotQualityStatusView._get_movement and post, stock_movements/services.py:1354 set_lot_quality_status

**Evidence** — Synthetic. StockMovementTestCase.user held stock.view and company purchase_orders.view with page access unconfigured. A new UNDER_TEST receipt changed to APPROVED with HTTP 200 and no inspection. The page-configured branch also accepts inventory_stock edit. The decision service checks the status vocabulary but no submitted test results.

**Reproduction** — Use tests/test_stock_movements.py StockMovementTestCase._issued_po and _create_and_post_receipt as receiver. As the stock viewer POST status APPROVED to /api/v1/stores/{store}/stock-movements/{movement}/quality-status/. Refresh the quality row.

**Expected behavior and remedy** — Require a scoped QC decision permission such as incoming_qc.decide and a valid inspection, specification and recorded results or a documented authorized exception. Apply the same control inside the service. Test both access modes.

**Dependencies and implementation risk** — Permission migration and incoming inspection workflow. High risk of disrupting receipt release. Agree an exception process before rollout.

---

## INV-02

**Critical · Missing lot status counts as available material**

**Business impact** — Missing release evidence can inflate eligible stock. The alternative balance is a control sensitivity check, not proof of unauthorized historical consumption.

**Source** — stock_movements/services.py:138 _issue_eligible_receipts, :831 post_material_issue, :38 create_receipt_in_movements

**Evidence** — Development. 36 of 42 receipts have no status, six are approved. Excluding only UNDER_TEST, ON_HOLD and REJECTED leaves missing rows eligible. Three of 34 stock groups are short under an explicit-approval-only calculation. New receipts do start UNDER_TEST.

**Reproduction** — Left join receipt movements to lot status. Group receipts minus issues by store, company, material and unit. Compare all receipts with positive APPROVED receipts only. There were no returns in this snapshot.

**Expected behavior and remedy** — Require explicit approval for each eligible lot. Have QA reconcile historical evidence and quarantine unresolved lots without inventing decisions. Tie each withdrawal to its approved source.

**Dependencies and implementation risk** — INV-03 and legacy evidence. High risk of changing displayed balances and stopping production.

---

## INV-03

**Critical · Issue ledger lacks a source-lot and expiry control**

**Business impact** — The ledger cannot demonstrate expiry eligibility or support a precise recall from these keys alone.

**Source** — receiving/models.py GoodsReceiptLine, stock_movements/models.py StockMovement and MaterialIssueMovement, stock_movements/services.py:831 post_material_issue and :1039 record_production_consumption

**Evidence** — Development and source. All 42 receipt movements had blank lot_reference. Receipt movement has no expiry field. Issue posting locks materials and subtracts aggregate quantities by material and unit. The issue movement links to issue and line without a receipt-lot allocation. Production custody records consumption downstream.

**Reproduction** — Inspect posted receipt and issue model relations. Trace batch_net_recorded_balances into post_material_issue and follow the issue to custody. Try to map an issue to a specific supplier lot and its valid-through date using those keys.

**Expected behavior and remedy** — Capture verified lot identity, expiry or retest policy, disposition and location. Allocate eligible lots under row locks, record immutable issue splits and link custody and returns. Test expiry boundaries, partial lots and recalls.

**Dependencies and implementation risk** — Receiving, inventory, BMR and approved material policies. High complexity. Never infer lot identity from historical quantities.

---

## DSP-02

**Critical · Dispatch evidence is not bound to the actual allocated lots**

**Business impact** — A shipment can be authorized using summary flags and lose its recall link. A complete chain from shipment to each released lot is unproven.

**Source** — bmr/views.py:1736 _dispatch_stock, :1755 _dispatch_quality_cases, :1793 DispatchTrackingListView._compute_stages, :2039 OrderDispatchConfirmActionView.post

**Evidence** — Synthetic DispatchInvoicePostgreSQLTests fixture had B12 stock, pending COA, zero BMRDocument rows and bmr_status YES. Confirmation succeeded and all ten resulting batch_no values were blank. The readiness query finds cases by order, sums allocations by line and omits COA state. Record creation uses the first line and production status instead of the allocated lots.

**Reproduction** — Run the stock-covered dispatch fixture once or use DSP-01. Compare the resulting batch number with allocation.stock.batch_number and inspect COA and BMR evidence. Review the no-case fallback and product-type exemptions.

**Expected behavior and remedy** — Persist dispatch lines and immutable stock allocation references. Require current release, applicable COA, final BMR and valid expiry for every shipped lot. Define permitted exemptions explicitly. Reconcile allocations to shipped and returned quantities.

**Dependencies and implementation risk** — FG-01 and DSP-01. High risk for multi-line and split-batch orders.

---

## DSP-03

**High · Development dispatch contradicts the sales order**

**Business impact** — The historical record cannot substantiate shipment or release. This may be legacy or demonstration data.

**Source** — bmr/models.py:323 DispatchRecord, sales_orders/models.py:24 SalesOrder, bmr/views.py:1978 OrderDispatchConfirmActionView.post

**Evidence** — Development. The sole dispatch joins to DRAFT with workflow_stage DISPATCHED. Its batch number is blank. No order document or finished-goods allocation matched. The current confirmation path checks CONFIRMED. Creation history is unknown.

**Reproduction** — Read-only join DispatchRecord to SalesOrder by company and text order ID. Compare status, workflow_stage, batch, order documents and allocations through sales lines.

**Expected behavior and remedy** — Investigate provenance and supporting evidence. Add a reconciliation report and guard transitions. Preserve the original history. Require approved exception handling before any correction.

**Dependencies and implementation risk** — Data owner, sales and QA. Medium risk of misclassifying demo data.

---

## COA-01

**High · Attachment approval bypasses canonical QA prerequisite**

**Business impact** — An approved certificate can precede release evidence. Parallel writes can also conflict with versioned decisions.

**Source** — quality/document_views.py:301 COADocumentApproveView.post, quality/document_services.py:198 approve_coa_document, quality/batch_quality_services.py:183 record_coa_decision

**Evidence** — Synthetic. Upload and approval of a synthetic attachment on a fresh case yielded QC PENDING, QA PENDING, COA APPROVED. The attachment service locks the attachment and directly updates the case. The canonical COA service checks QA first.

**Reproduction** — Open a numbered case, call upload_coa_document with a synthetic file and case ID, then approve_coa_document. Refresh the case and compare with record_coa_decision. This probe used the service layer.

**Expected behavior and remedy** — Delegate approval and rejection to a common versioned service. Lock case and attachment in a consistent order. Validate release, document revision, signer and hash. Test pending and superseded certificates.

**Dependencies and implementation risk** — QA state machine and document register. High risk for existing attachment versions.

---

## BMR-01

**High · Editable JSON BMR is not protected like structured BMR lines**

**Business impact** — A later stale form can replace manufacturing evidence used for reconciliation.

**Source** — bmr/views.py:148 BMRDocumentListCreateView.post, bmr/models.py:73 BMRDocument, bmr/services.py:80 update_bmr_line

**Evidence** — Source. The JSON path locks an existing row, overwrites data, batch_no, order_id and draft state, and can match by batch after an order lookup. There is no expected version in this path or unique business key in BMRDocument. Structured BMRLine uses a version check.

**Reproduction** — Compare two editors reading the same JSON document and saving different snapshots sequentially in QA. Inspect the assignment block near lines 228–249 and compare with update_bmr_line. Lost edits are a source-level risk, not a measured race.

**Expected behavior and remedy** — Bind to a plan and revision. Require version checks, immutable approved snapshots, controlled amendments and uniqueness for active records. Test concurrent initial creation and stale saves.

**Dependencies and implementation risk** — BMR form variants and FG-01. High risk of merging legitimate revisions.

---

## FIN-01

**High · Invoice rounding can erase the payable amount**

**Business impact** — An internally consistent but commercially incorrect invoice can satisfy the invoice gate.

**Source** — bmr/dispatch_invoice.py:52 valid_dispatch_invoice and :70 _valid_sheet_total, frontend-junior/src/features/invoice/InvoiceViewPage.jsx:876 rounding_off_override

**Evidence** — Synthetic. The saved_invoice fixture totals 106. Setting rounding_off_override to -106 and total to zero returned True. The validator accepts an unrestricted adjustment. It validates the sheet without order-line identity.

**Reproduction** — Copy tests/test_dispatch_invoice.py saved_invoice, change only the override and total as described and call valid_dispatch_invoice. Expected rejection for an unauthorized full offset.

**Expected behavior and remedy** — Recompute totals from authorized sales lines with Decimal arithmetic. Bound rounding to the approved currency rule and route discounts or credits through authorization. Test tax rounding and free supplies separately.

**Dependencies and implementation risk** — Finance policy and invoice editor. Medium to high risk for existing rounding conventions.

---

## FIN-02

**High · Locked invoice can be replaced after dispatch**

**Business impact** — The only saved evidence for a dispatched invoice can change after shipment.

**Source** — bmr/views.py:1595 OrderDocumentSaveView.post, bmr/models.py OrderDocumentRecord

**Evidence** — Synthetic. After confirmation, set the fixture production record to locked and in_records. The same authorized actor saved a replacement object with only a changed flag. HTTP 200 left the invoice COMPLETED. The code exempts invoices from the lock, defaults to COMPLETED and uses update_or_create.

**Reproduction** — Use DSP-01 fixture, then POST doc_type INVOICE and synthetic replacement data through OrderDocumentSaveView. Refresh the document and compare with the pre-dispatch snapshot.

**Expected behavior and remedy** — Validate on save. Freeze the exact issued invoice revision and link it to shipment. Require a numbered correction or credit and retain the original. Add optimistic concurrency and an audit trail.

**Dependencies and implementation risk** — FIN-01, dispatch records and finance sign-off. High implementation risk for corrections and existing document imports.

---

## DB-01

**High · Runtime schema does not match the checkout**

**Business impact** — ORM reads expecting the new fields can fail across authentication and HR. Synthetic model tests cannot certify the current database.

**Source** — users/models.py User, users/migrations/0005_user_page_access_configured_user_role.py Migration, permissions/migrations/0041_userpageaccess.py Migration, hrms/migrations/0002_employeeshiftassignment_hrmscompanysettings_and_more.py Migration

**Evidence** — Development. 161 of 165 recognized migrations applied. Both new user fields, the page-access table and two HR tables are absent. The fourth pending step is SEC-01. Thirteen active users exist.

**Reproduction** — Compare MigrationExecutor.migration_plan to graph leaves and inspect information_schema for users_user.role, page_access_configured, permissions_userpageaccess, hrms_employeeshiftassignment and hrms_hrmscompanysettings.

**Expected behavior and remedy** — Hold deployment. Obtain approval for schema rehearsal, recovery verification and role comparison on an isolated clone. Require zero pending migrations and a compatible rollback plan before deployment.

**Dependencies and implementation risk** — SEC-01 and backup rehearsal. High risk from access and data transformations.

---

## SEC-01

**High · Pending migration converts scoped roles to global defaults**

**Business impact** — Access loss or unintended expansion across companies. Actual loss depends on prior entitlements.

**Source** — permissions/migrations/0042_migrate_existing_users_page_access.py:6 migrate_existing_users and permissions/page_registry.py:500 get_role_defaults

**Evidence** — Source and read-only simulation. Company and store role names are combined per user. SUPER_ADMIN would set global is_superuser. No new promotion matched in development. Nine of 13 active users have no recognized mapping and would receive dashboard and self-service view defaults with page access configured.

**Reproduction** — Project the active role union by user using the migration conditions. Count unmatched non-superusers and scoped SUPER_ADMIN roles. Compare FALLBACK_DEFAULTS and per-company permissions. Do not execute the migration.

**Expected behavior and remedy** — Require a signed before-and-after matrix per user, company and store. Keep scoped grants scoped. Separate global elevation from data conversion and freeze the mapping for review.

**Dependencies and implementation risk** — DB-01 and business role owners. High change risk. Rehearse inactive and multi-role memberships.

---

## SEC-02

**High · Database and media artifacts tracked in Git**

**Business impact** — Repository readers may receive confidential data or environment material.

**Source** — Repository root backup_cmhp_new_dev.sql, backup_cmhp_new_dev.sql.gz, backup_cmhp_new_dev_phase1.dump, cmhp_code.tar.gz, media.zip and backend/backup_before_records_dispatch.dump, backend/backup_cmhp_new_dev_before_task.dump. Git index and HEAD tree

**Evidence** — Git lists all seven paths. HEAD contains a 1,781,454-byte SQL file and 33,481-byte media archive. Contents, external exposure and production origin were not established.

**Reproduction** — Use git ls-files and git ls-tree -rl HEAD on those names. Inspect repository access logs through an authorized owner without distributing archive contents.

**Expected behavior and remedy** — Restrict distribution pending classification. Review access and archive custody. Move future backups into controlled encrypted storage and add commit checks. Handle any exposure through an approved response plan.

**Dependencies and implementation risk** — Security, data owner and backup owner. High risk for any history remediation. No files or history were changed.

---

## SEC-03

**High · Audit and inventory tables rely on application write discipline**

**Business impact** — Privileged accidental changes can undermine evidence and stock reconciliation. Production permissions remain unknown.

**Source** — audit/models.py:8 AuditLog, stock_movements/models.py StockMovement and MaterialIssueMovement

**Evidence** — Development connection has UPDATE and DELETE on audit_auditlog and UPDATE on stock_movements_stockmovement. No noninternal trigger protects those three tables. A batch decision modification trigger is separately enabled. The inventory models restrict normal instance changes.

**Reproduction** — Read has_table_privilege and pg_trigger for the three relations. Compare model save and delete restrictions with queryset and database permissions. No mutation is required.

**Expected behavior and remedy** — Use separate least-privileged runtime and administration roles, append-only controls and independently retained audit evidence. Validate maintenance and error correction procedures.

**Dependencies and implementation risk** — Database administration and retention policy. High risk for legitimate maintenance operations.

---

## SEC-04

**Medium · Transport security depends on environment overrides**

**Business impact** — An incomplete deployment may lack transport protection for user sessions.

**Source** — backend/config/settings/production.py:23–30 production settings

**Evidence** — Source. DEBUG is off and allowed hosts are required. SSL redirect, secure session, CSRF and refresh cookie defaults are false, HSTS defaults to zero. Actual edge and production settings were not available.

**Reproduction** — Review resolved settings and proxy controls in an authorized staging deployment. Check secure flags without printing tokens.

**Expected behavior and remedy** — Define secure deployment defaults and verify the trusted proxy, cookies, TLS and HSTS rollout in staging.

**Dependencies and implementation risk** — Infrastructure team and proxy topology. Medium risk of redirect loops or login disruption.

---

## PERF-01

**High · Concurrent searches exceed the one-second target**

**Business impact** — Search may slow under load. These measurements cannot isolate database time from Python and scheduling.

**Source** — products/views.py:69 ProductListCreateView.get_queryset and catalog/views.py:311 MaterialListCreateView.get_queryset

**Evidence** — Synthetic. At 100 simultaneous requests product P95 was 2541.7 ms and material P95 was 1988.6 ms. HTTP 200 for all 370 measured calls. One burst per level with setup excluded from latency. Shared host contention possible.

**Reproduction** — Seed 4,000 products and 15,000 materials. Force-authenticate a synthetic administrator, warm connections, synchronize 10, 25, 50 and 100 requests for search=9999 and page_size=25. See performance report.

**Expected behavior and remedy** — Repeat under a representative server and query mix. Profile SQL, serialization, connection waits and worker saturation. Add targeted search indexes only if measured plans justify them.

**Dependencies and implementation risk** — Deployment sizing and representative data. Medium risk of unnecessary indexes or excess connections.

---

## PERF-02

**High · Live tracking loads the company history before filtering**

**Business impact** — Cost grows with historical volume and multiple concurrent users can amplify memory demand.

**Source** — bmr/views.py:1853 DispatchTrackingListView.get, especially lines 1875–1895

**Evidence** — Source. Builds a set of all dispatched IDs, materializes sales orders with prefetched lines, loads statuses and iterates invoice JSON before returning results. Synthetic 1,001-order sparse-company search required 11 queries. A separate 101,001-row ID sort took 267.369 ms before model hydration.

**Reproduction** — Inspect so_list and the position of the search and pagination logic. Compare the tracking endpoint with selective search across increasing histories in synthetic QA.

**Expected behavior and remedy** — Move company-scoped exclusions and filters to SQL. Page stable order IDs first, then fetch related data only for that page. Measure query count, peak memory and response equivalence.

**Dependencies and implementation risk** — DSP-02 and reporting semantics. Medium to high risk of changing result ordering or totals.

---

## DB-02

**Low · Legacy storage allocation is dominated by indexes**

**Business impact** — Potential maintenance overhead. No immediate capacity problem was established.

**Source** — stock_movements/models.py MaterialIssueMovement.Meta and catalog/models.py Material.Meta

**Evidence** — Development. MaterialIssueMovement has four rows, 8,192 heap bytes and 14,401,536 index bytes across nine indexes. Material has 46 rows, 8,192 heap bytes and 3,153,920 index bytes. The totals do not prove bloat.

**Reproduction** — Compare pg_relation_size, pg_indexes_size and pg_total_relation_size and inspect index definitions and utilization over a representative period.

**Expected behavior and remedy** — Measure index occupancy, use and historical churn before considering maintenance. Preserve uniqueness and foreign key coverage.

**Dependencies and implementation risk** — Database administrator. Low investigation risk. Any rebuild requires separate approval.

---

## TEST-01

**Medium · Migration-dependent tests and old failures need separate baselines**

**Business impact** — A partial run can disguise schema regressions or create misleading failures. Old failures cannot be assumed resolved.

**Source** — backend/tests/test_batch_quality.py:565 and :583 raw trigger tests, backend/tests/test_receiving.py:651 GoodsReceiptContainerAndInvoiceReferenceTests.setUp, _audit_backend_tests.log

**Evidence** — October log recorded six failures and 67 errors, including repeated foreign-key truncation errors. Fresh model-only QA omitted a trigger and example container fixtures. Two trigger tests failed and six receiving tests errored. All six passed with synthetic BAG. Development has the trigger but no BAG.

**Reproduction** — Run these classes first against a model-only isolated schema and then compare the migration-defined prerequisites. Inspect receiving/migrations/0004_seed_example_container_types.py and quality/migrations/0008_batchqualitycase_coa_uniqueness_and_trigger.py. No migrations were applied.

**Expected behavior and remedy** — Create explicit fixtures, separate schema-parity tests and use a separately approved migration-complete QA baseline. Re-run the full suite including transaction tests with line and branch coverage.

**Dependencies and implementation risk** — DB-01 and test infrastructure. Medium risk of masking real failures if assertions are weakened.

---

## ARCH-01

**Medium · Client release identity is uncertain**

**Business impact** — A deployment may select an unintended UI or test the wrong access model.

**Source** — frontend/src/routes/AppRoutes.jsx at HEAD 505f560 and frontend-junior/src/routes/AppRoutes.jsx AppRoutes

**Evidence** — 229 tracked frontend files were already absent when checked in this audit. Git retains the 26-path client. The available client declares 43 paths including dispatch and invoice screens. Only the latter was tested.

**Reproduction** — Compare git diff --name-only with both Git tree route definitions and inspect deployment build paths.

**Expected behavior and remedy** — Confirm the authoritative client and build commit. Pin the release manifest and test its route and API contracts. Preserve existing working-tree decisions.

**Dependencies and implementation risk** — Release owner. Medium risk of building an unintended client.

---

## ARCH-02

**Medium · Shared handlers have overlapping URLs and interdependent modules**

**Business impact** — Control changes can diverge across workflows. Shared URLs alone do not imply a bypass.

**Source** — backend/config/urls.py:18–21 and apps/bmr/urls.py, apps/quality/qc_slip_urls.py, bmr/views.py and quality/batch_quality_services.py

**Evidence** — 404 patterns resolve to 273 handler names. BMR accounts for 144 paths under four mounts. QC slip URLs also have aliases. Reciprocal imports exist between BMR and quality, receiving and purchasing, sales and batch plans. No alias-specific permission failure was demonstrated.

**Reproduction** — Group API_PATHS.csv by handler and compare IMPORTS.csv in both directions. Trace the separate order and batch approval implementations.

**Expected behavior and remedy** — Centralize decision logic, establish canonical paths and test identical scope and authorization on supported aliases. Inventory consumers before deprecation.

**Dependencies and implementation risk** — API clients, legacy integrations and QA. Medium change risk.

---

## QA-03

**High · Same operator can record QC and final QA approval**

**Business impact** — Independent review is not enforced by this service when duties overlap.

**Source** — quality/batch_quality_services.py:55 record_qc_decision and :93 record_qa_release, quality/batch_quality_views.py:146 and :171

**Evidence** — Synthetic. The fixture operator with both permissions approved QC and QA on one case. The QA service checks outcome and prior release but does not compare the decision maker. Role separation in production was not verified.

**Reproduction** — Grant both fixture permissions in QA. Use the same actor for QC and QA with fresh versions. Inspect decided_by on both records.

**Expected behavior and remedy** — Have the quality owner formalize separation requirements and approved exceptions. Enforce the signer rule at decision time, record the justification and test dual-role users.

**Dependencies and implementation risk** — Role design and shift coverage. Medium risk of work stoppage without an independent approver.
