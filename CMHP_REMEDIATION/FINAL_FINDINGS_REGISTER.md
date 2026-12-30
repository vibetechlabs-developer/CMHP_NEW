# Final findings register | 15 December 2026

4 VERIFIED, 17 IN PROGRESS and 4 BLOCKED. Each entry combines the original audit, the retained implementation and this run. Relative feature paths refer to frontend-junior/src/features and app paths to backend/apps. See CHANGES.csv for exact paths and digests. Tests listed are included in the backend suite unless identified as separate probes or external acceptance work. See FINAL_TEST_EVIDENCE.md. Historical baseline counts and planned negative scenarios are distinct from the fresh evidence. The only new implementation delta is the material return safeguard in backend/apps/stock_movements/services.py, with regression coverage in backend/tests/test_return_release.py. CHANGES.csv is the preserved 14 December baseline. See FINAL_TEST_EVIDENCE.md for updated hashes.

## DSP-01 · Critical · Dispatch confirmation duplicates the same shipment

Status **VERIFIED**

15 December reassessment - Ten restored-cluster workers returned 200 with one B12 record, one event, one line of 10 and invoice v1. One shipment per order only.

Implementation paths - bmr/views.py, bmr/models.py, tests/test_dispatch_invoice.py.

Implementation and evidence — Locked confirmation and unique company/order key in bmr 0007. The reservation becomes one shipment line per allocation. Retry returns the recorded result. Synthetic ten-way race produced one confirmation, one event, one linked quantity of 10. This design permits one shipment per order.

Root cause and audit baseline — Synthetic. Ten synchronized calls returned HTTP 200 and produced ten DispatchRecord rows and ten confirmation audit rows for one order. The read and validation precede atomic() at line 2039. The development schema has no non-PK unique dispatch index.

Baseline source locations — bmr/views.py:1978 OrderDispatchConfirmActionView.post and bmr/models.py:323 DispatchRecord

Regression scenario — Use tests/test_dispatch_invoice.py DispatchInvoicePostgreSQLTests.setUpTestData in isolated PostgreSQL. Synchronize ten workers with separate connections and call confirm() once each. Count records and audit events by company and order.

Impact — Duplicate shipment instructions and unreliable dispatch history. No physical shipment was attempted.

Required change and acceptance criteria — Lock the canonical sales order before reading readiness. Revalidate all mutable prerequisites inside one transaction. Enforce one confirmation per shipment identity and return the existing result on retry. Require ten retries to produce one posting and one business event.

Migration — bmr 0007, audit 0003. See RECOVERY.md before rollout.

Affected objects — bmr_dispatchrecord, bmr_dispatchline, bmr_orderdispatchauditlog.

Retest — test_dispatch_invoice, qa_isolated_suite restore.

Dependencies and compatibility — Sales, quality, inventory and existing document reconciliation. High risk if partial shipments are allowed. Define the shipment key first.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## FG-01 · Critical · Rejected batch posted from a draft manufacturing record

Status **IN PROGRESS**

15 December reassessment - An order hold blocked allocation. Retest removed eligibility. Full manufacturing signature and independently reconciled consumption checks remain outstanding.

Implementation paths - quality/batch_quality_services.py, quality/finished_goods_views.py.

Implementation and evidence — post_finished_goods_stock checks the latest decision history, packaging and a single matching reconciled BMR. Stock availability rechecks release. test_batch_quality covers incomplete evidence, valid posting and subsequent rejection. No historical stock changed. The quantity check cannot independently verify every required signature or prove consumption for legacy BMRs.

Root cause and audit baseline — Synthetic. QC REJECTED, QA APPROVED and packaging QA APPROVED persisted together. A draft BMR with verified_packed_quantity 50 produced 50 finished units. Service checks packaging flags, looks up a document by batch or fallback identifiers and accepts JSON without requiring a final signed revision. The API at quality/finished_goods_views.py:94 delegates to this service.

Baseline source locations — quality/batch_quality_services.py:386 post_finished_goods_stock and :55 record_qc_decision

Regression scenario — Build BatchQualityTestCase.setUp. Approve QC, QA and COA, finish packaging and approve it. Record a new QC rejection with the latest version. Save an is_draft BMRDocument for the batch with 50 packed units. Call the posting service with the current version. Inspect stock and fg_posted.

Impact — Unreleased goods can enter the finished inventory ledger. The test demonstrated posting, not physical distribution.

Required change and acceptance criteria — Require an exact signed BMR revision linked to the plan, current positive QC, QA, COA and packaging decisions and reconciled consumption. Lock the release and document versions. Block draft, rejected, mismatched and superseded records independently.

Migration — No new release columns. See RECOVERY.md before rollout.

Affected objects — quality_batchqualitycase, quality_batchqualitydecision, quality_finishedgoodsstock, bmr_bmrdocument.

Retest — test_batch_quality, test_release_trace.

Dependencies and compatibility — QA-02, COA-01, BMR-01 and manufacturing sign-off. High risk because existing inventory may need controlled review.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## QA-01 · Critical · Order release succeeds without a QC decision

Status **VERIFIED**

15 December reassessment - Chrome saw 400 before QC and 200 with independent review. The suite also exercises missing and incomplete coverage. Order release is only one stage.

Implementation paths - bmr/views.py, quality/batch_quality_services.py.

Implementation and evidence — ProductionOrderQaReleaseView requires confirmed ownership, permission, remarks and decisions for every batch plan. test_batch_quality covers missing evidence and a recorded actor. Order approval is distinct from packaging clearance.

Root cause and audit baseline — Synthetic. A permitted operator posted an empty body for a numbered plan before case creation. HTTP 200 persisted RELEASED. Outcome defaults to release, the query uses first(), and the rejection check only runs if a QC decision exists. The batch service rejects absent QC.

Baseline source locations — bmr/views.py:535 ProductionOrderQaReleaseView.post and quality/batch_quality_services.py:93 record_qa_release

Regression scenario — Use BatchQualityTestCase.setUp before opening a case. POST {} to /api/v1/companies/{company}/production-statuses/{order}/qa-release/ as the QA operator. Read ProductionOrderStatus.qa_status.

Impact — A release indicator can be recorded without affirmative QC. This alone does not satisfy every dispatch gate.

Required change and acceptance criteria — Require an explicit decision. Route all writes through one release service validating every applicable batch and latest decision under lock. No case, partial coverage or absent result must block release.

Migration — No. See RECOVERY.md before rollout.

Affected objects — bmr_productionorderstatus, quality_batchqualitycase, audit_auditlog.

Retest — test_batch_quality, test_phase1_security.

Dependencies and compatibility — Batch identity, historical orders and React workflows. High risk of blocking legacy orders without a reviewed transition.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## QA-02 · Critical · QC retest leaves downstream approvals valid

Status **IN PROGRESS**

15 December reassessment - Rejected the synthetic batch after shipping. Current release was blocked and one historical shipment retained. No recall completion or CAPA demonstrated.

Implementation paths - quality/batch_quality_services.py, bmr/views.py.

Implementation and evidence — QC retest now resets the dependent batch flags and places released, unshipped orders on HOLD. Old decisions remain available. See test_order_release_needs_all_batch_decisions_and_records_actor and test_independent_release_retest_and_finished_stock. A shipped retest still requires a demonstrated investigation, recall and CAPA path.

Root cause and audit baseline — Synthetic. APPROVED QC followed by QA approval and a current-version QC rejection produced QC_REJECTED with QA still APPROVED. Packaging approval also survived in FG-01. A version check prevents stale writes but permits this sequential transition.

Baseline source locations — quality/batch_quality_services.py:55 record_qc_decision, :93 record_qa_release, :327 record_packaging_decision

Regression scenario — Use the same case and current versions for QC approval, QA approval, then QC rejection. Read case fields and decisions. Repeat after packaging approval.

Impact — Contradictory release signals can survive a failed retest.

Required change and acceptance criteria — Use an explicit retest or recall transition. Preserve historical decisions, suspend downstream approvals and quarantine affected stock and allocations atomically. Require fresh independent authorization before resuming.

Migration — No. See RECOVERY.md before rollout.

Affected objects — quality_batchqualitycase, quality_batchqualitydecision, bmr_productionorderstatus.

Retest — test_batch_quality, test_release_trace.

Dependencies and compatibility — FG-01, DSP-02 and recall policy. High risk for batches already shipped.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## INV-01 · Critical · Stock viewer can approve an incoming lot

Status **IN PROGRESS**

15 December reassessment - Incoming inspection and explicit decision permissions were exercised. The separate return endpoint accepted RELEASED_USABLE from a stock poster without QC rights or reason. decide_material_return_disposition now enforces the existing QC scope on release, evidence and an eligible single-source unused return. No migration or conversion. See test_return_release and the documented return replay. QA must approve the authority matrix and inspection specification policy.

Implementation paths - stock_movements/services.py, tests/test_stock_movements.py, tests/test_return_release.py.

Implementation and evidence — Stock services require store incoming_qc.decide, company access and submitted inspection evidence for approval. test_stock_movements covers viewer denial and authorized approval. Test results are free text. Specification linkage still needs review.

Root cause and audit baseline — Synthetic. StockMovementTestCase.user held stock.view and company purchase_orders.view with page access unconfigured. A new UNDER_TEST receipt changed to APPROVED with HTTP 200 and no inspection. The page-configured branch also accepts inventory_stock edit. The decision service checks the status vocabulary but no submitted test results.

Baseline source locations — stock_movements/views.py:895 LotQualityStatusView._get_movement and post, stock_movements/services.py:1354 set_lot_quality_status

Regression scenario — Use tests/test_stock_movements.py StockMovementTestCase._issued_po and _create_and_post_receipt as receiver. As the stock viewer POST status APPROVED to /api/v1/stores/{store}/stock-movements/{movement}/quality-status/. Refresh the quality row.

Impact — Raw or packaging material becomes eligible without demonstrated QC authorization or evidence.

Required change and acceptance criteria — Require a scoped QC decision permission such as incoming_qc.decide and a valid inspection, specification and recorded results or a documented authorized exception. Apply the same control inside the service. Test both access modes.

Migration — No role conversion. See RECOVERY.md before rollout.

Affected objects — stock_movements_lotqualitystatus, quality_incominginspection, quality_inspectionobservation.

Retest — test_stock_movements.

Dependencies and compatibility — Permission migration and incoming inspection workflow. High risk of disrupting receipt release. Agree an exception process before rollout.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## INV-02 · Critical · Missing lot status counts as available material

Status **VERIFIED**

15 December reassessment - Missing decision is excluded. An under-test flag and a blank source lot each independently blocked another withdrawal. The inspected 36 missing decisions remain untouched.

Implementation paths - stock_movements/services.py, tests/test_material_issues.py.

Implementation and evidence — Eligibility requires explicit approval, supplier and lot identity and valid dates. test_material_issues covers absent status, rejection and date cutoffs. Existing unclassified stock stays quarantined pending evidence review.

Root cause and audit baseline — Development. 36 of 42 receipts have no status, six are approved. Excluding only UNDER_TEST, ON_HOLD and REJECTED leaves missing rows eligible. Three of 34 stock groups are short under an explicit-approval-only calculation. New receipts do start UNDER_TEST.

Baseline source locations — stock_movements/services.py:138 _issue_eligible_receipts, :831 post_material_issue, :38 create_receipt_in_movements

Regression scenario — Left join receipt movements to lot status. Group receipts minus issues by store, company, material and unit. Compare all receipts with positive APPROVED receipts only. There were no returns in this snapshot.

Impact — Missing release evidence can inflate eligible stock. The alternative balance is a control sensitivity check, not proof of unauthorized historical consumption.

Required change and acceptance criteria — Require explicit approval for each eligible lot. Have QA reconcile historical evidence and quarantine unresolved lots without inventing decisions. Tie each withdrawal to its approved source.

Migration — stock_movements 0007 and receiving 0007. See RECOVERY.md before rollout.

Affected objects — stock_movements_lotqualitystatus, receiving_goodsreceiptline.

Retest — test_material_issues.

Dependencies and compatibility — INV-03 and legacy evidence. High risk of changing displayed balances and stopping production.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## INV-03 · Critical · Issue ledger lacks a source-lot and expiry control

Status **IN PROGRESS**

15 December reassessment - One synthetic lot linked five consumed units to a customer shipment. Four local issues have no plan, order or lot split. Multi-source returns are held for reconciliation. Historic provenance remains open.

Implementation paths - receiving/models.py, receiving/services.py, stock_movements/models.py, stock_movements/services.py, store/InwardStockModal.jsx.

Implementation and evidence — Receiving 0007 stores nullable expiry and retest dates. Stock movements 0007 adds issue splits and defaults to quarantine. A receipt movement is the internal lot identity. test_earlier_expiry_consumed_first_across_receipts verifies 12 plus 8 against two receipts for an issue of 20. Competing issues for 40 against 60 produced a single split. test_release_trace follows one batch-linked supplier lot through consumption to a single customer shipment. Orders without a batch-plan link, legacy provenance and multi-lot returns still need reconciliation.

Root cause and audit baseline — Development and source. All 42 receipt movements had blank lot_reference. Receipt movement has no expiry field. Issue posting locks materials and subtracts aggregate quantities by material and unit. The issue movement links to issue and line without a receipt-lot allocation. Production custody records consumption downstream.

Baseline source locations — receiving/models.py GoodsReceiptLine, stock_movements/models.py StockMovement and MaterialIssueMovement, stock_movements/services.py:831 post_material_issue and :1039 record_production_consumption

Regression scenario — Inspect posted receipt and issue model relations. Trace batch_net_recorded_balances into post_material_issue and follow the issue to custody. Try to map an issue to a specific supplier lot and its valid-through date using those keys.

Impact — The ledger cannot demonstrate expiry eligibility or support a precise recall from these keys alone.

Required change and acceptance criteria — Capture verified lot identity, expiry or retest policy, disposition and location. Allocate eligible lots under row locks, record immutable issue splits and link custody and returns. Test expiry boundaries, partial lots and recalls.

Migration — receiving 0007, stock_movements 0007 and audit 0003. See RECOVERY.md before rollout.

Affected objects — receiving_goodsreceiptline, stock_movements_stockmovement, stock_movements_issuelotallocation, stock_movements_materialissuemovement.

Retest — test_material_issues, test_production_custody, test_release_trace, test_phase1_scalability.

Dependencies and compatibility — Receiving, inventory, BMR and approved material policies. High complexity. Never infer lot identity from historical quantities.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## DSP-02 · Critical · Dispatch evidence is not bound to the actual allocated lots

Status **IN PROGRESS**

15 December reassessment - Traced a single numbered batch to a customer and 50 shipped units. Mixed lots, historical documents and certificate exemptions require review.

Implementation paths - bmr/models.py, bmr/views.py, tests/test_release_trace.py.

Implementation and evidence — DispatchLine ties each shipment to its allocation. Confirmation rechecks order, batch evidence, BMR, invoice and stock under locks. test_dispatch_invoice and the B12 race cover synthetic shipment linkage. Verify legacy document equivalence, physical custody and mixed-lot reconciliation before release.

Root cause and audit baseline — Synthetic DispatchInvoicePostgreSQLTests fixture had B12 stock, pending COA, zero BMRDocument rows and bmr_status YES. Confirmation succeeded and all ten resulting batch_no values were blank. The readiness query finds cases by order, sums allocations by line and omits COA state. Record creation uses the first line and production status instead of the allocated lots.

Baseline source locations — bmr/views.py:1736 _dispatch_stock, :1755 _dispatch_quality_cases, :1793 DispatchTrackingListView._compute_stages, :2039 OrderDispatchConfirmActionView.post

Regression scenario — Run the stock-covered dispatch fixture once or use DSP-01. Compare the resulting batch number with allocation.stock.batch_number and inspect COA and BMR evidence. Review the no-case fallback and product-type exemptions.

Impact — A shipment can be authorized using summary flags and lose its recall link. A complete chain from shipment to each released lot is unproven.

Required change and acceptance criteria — Persist dispatch lines and immutable stock allocation references. Require current release, applicable COA, final BMR and valid expiry for every shipped lot. Define permitted exemptions explicitly. Reconcile allocations to shipped and returned quantities.

Migration — bmr 0007 and audit 0003. See RECOVERY.md before rollout.

Affected objects — bmr_dispatchline, quality_finishedgoodsallocation, quality_finishedgoodsstock.

Retest — test_dispatch_invoice, test_release_trace.

Dependencies and compatibility — FG-01 and DSP-01. High risk for multi-line and split-batch orders.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## DSP-03 · High · Development dispatch contradicts the sales order

Status **BLOCKED**

15 December reassessment - Data and approval blocker. X1 has a matching event, zero documents and zero allocations. Sales, customer and QA must sign a source reconciliation before correction. See HISTORICAL_DATA_RECONCILIATION.md.

Implementation paths - bmr/views.py, tests/test_dispatch_invoice.py.

Implementation and evidence — New confirmation rejects invalid orders. The existing DRAFT order marked DISPATCHED has no defensible batch reconstruction from the observed records. Sales and QA must reconcile source documents and authorize any corrective entry. Preserve the original.

Root cause and audit baseline — Development. The sole dispatch joins to DRAFT with workflow_stage DISPATCHED. Its batch number is blank. No order document or finished-goods allocation matched. The current confirmation path checks CONFIRMED. Creation history is unknown.

Baseline source locations — bmr/models.py:323 DispatchRecord, sales_orders/models.py:24 SalesOrder, bmr/views.py:1978 OrderDispatchConfirmActionView.post

Regression scenario — Read-only join DispatchRecord to SalesOrder by company and text order ID. Compare status, workflow_stage, batch, order documents and allocations through sales lines.

Impact — The historical record cannot substantiate shipment or release. This may be legacy or demonstration data.

Required change and acceptance criteria — Investigate provenance and supporting evidence. Add a reconciliation report and guard transitions. Preserve the original history. Require approved exception handling before any correction.

Migration — No data repair. See RECOVERY.md before rollout.

Affected objects — sales_orders_salesorder, bmr_dispatchrecord.

Retest — test_dispatch_invoice and independent historical review.

Dependencies and compatibility — Data owner, sales and QA. Medium risk of misclassifying demo data.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## COA-01 · High · Attachment approval bypasses canonical QA prerequisite

Status **IN PROGRESS**

15 December reassessment - Tested guarded file access and stale approval. Direct file hosting and every external export still need deployment evidence.

Implementation paths - quality/document_views.py, quality/document_services.py, quality/document_serializers.py, bmr/views.py.

Implementation and evidence — Approval delegates to record_coa_decision and checks stored length, checksum and expiry. Download rechecks release, reference and file integrity. Pending preview requires the approval role. Generic saving is blocked and order detail no longer substitutes product or company certificates. See test_document_management and test_no_certificate_fallback_for_completed_order. Verify direct media access restrictions and all export clients at deployment.

Root cause and audit baseline — Synthetic. Upload and approval of a synthetic attachment on a fresh case yielded QC PENDING, QA PENDING, COA APPROVED. The attachment service locks the attachment and directly updates the case. The canonical COA service checks QA first.

Baseline source locations — quality/document_views.py:301 COADocumentApproveView.post, quality/document_services.py:198 approve_coa_document, quality/batch_quality_services.py:183 record_coa_decision

Regression scenario — Open a numbered case, call upload_coa_document with a synthetic file and case ID, then approve_coa_document. Refresh the case and compare with record_coa_decision. This probe used the service layer.

Impact — An approved certificate can precede release evidence. Parallel writes can also conflict with versioned decisions.

Required change and acceptance criteria — Delegate approval and rejection to a common versioned service. Lock case and attachment in a consistent order. Validate release, document revision, signer and hash. Test pending and superseded certificates.

Migration — No. See RECOVERY.md before rollout.

Affected objects — quality_coadocumentattachment, quality_batchqualitydecision, quality_batchqualitycase.

Retest — test_document_management, test_batch_quality, test_dispatch_invoice.

Dependencies and compatibility — QA state machine and document register. High risk for existing attachment versions.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## BMR-01 · High · Editable JSON BMR is not protected like structured BMR lines

Status **IN PROGRESS**

15 December reassessment - Chrome retrieved original content after amendment and saw stale save 409. Concurrent first creation and signature semantics need independent validation.

Implementation paths - bmr/models.py, bmr/views.py, production/BmrForm.jsx, production/bmrDbService.js.

Implementation and evidence — bmr 0008 adds versions and DocumentRevision snapshots. Save checks expected version and restricts changes. Client propagates versions. test_released_bmr_cannot_be_reopened_or_shadowed rejects locked edits. Chrome verified explicit final-to-draft revision, stale rejection and retrieval of original content through the API. Confirm all operator screens in UAT.

Root cause and audit baseline — Source. The JSON path locks an existing row, overwrites data, batch_no, order_id and draft state, and can match by batch after an order lookup. There is no expected version in this path or unique business key in BMRDocument. Structured BMRLine uses a version check.

Baseline source locations — bmr/views.py:148 BMRDocumentListCreateView.post, bmr/models.py:73 BMRDocument, bmr/services.py:80 update_bmr_line

Regression scenario — Compare two editors reading the same JSON document and saving different snapshots sequentially in QA. Inspect the assignment block near lines 228–249 and compare with update_bmr_line. Lost edits are a source-level risk, not a measured race.

Impact — A later stale form can replace manufacturing evidence used for reconciliation.

Required change and acceptance criteria — Bind to a plan and revision. Require version checks, immutable approved snapshots, controlled amendments and uniqueness for active records. Test concurrent initial creation and stale saves.

Migration — bmr 0008, audit 0003. See RECOVERY.md before rollout.

Affected objects — bmr_bmrdocument, bmr_documentrevision.

Retest — test_dispatch_invoice, qa_isolated_suite browser.

Dependencies and compatibility — BMR form variants and FG-01. High risk of merging legitimate revisions.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## FIN-01 · High · Invoice rounding can erase the payable amount

Status **IN PROGRESS**

15 December reassessment - The 50 x 20 invoice with two 3% components reconciled to 1,060. Historical rounding and credits need finance sign-off.

Implementation paths - bmr/dispatch_invoice.py, invoice/InvoiceViewPage.jsx.

Implementation and evidence — Positive totals and bounded adjustments enforced in dispatch_invoice.py. Counter comparison includes product, quantity and rate. Legacy names must match unambiguously. test_dispatch_invoice covers substitutions, zero totals, invalid lines, rounding and mismatches. Confirm tax schedules and representative historical descriptions with Finance.

Root cause and audit baseline — Synthetic. The saved_invoice fixture totals 106. Setting rounding_off_override to -106 and total to zero returned True. The validator accepts an unrestricted adjustment. It validates the sheet without order-line identity.

Baseline source locations — bmr/dispatch_invoice.py:52 valid_dispatch_invoice and :70 _valid_sheet_total, frontend-junior/src/features/invoice/InvoiceViewPage.jsx:876 rounding_off_override

Regression scenario — Copy tests/test_dispatch_invoice.py saved_invoice, change only the override and total as described and call valid_dispatch_invoice. Expected rejection for an unauthorized full offset.

Impact — An internally consistent but commercially incorrect invoice can satisfy the invoice gate.

Required change and acceptance criteria — Recompute totals from authorized sales lines with Decimal arithmetic. Bound rounding to the approved currency rule and route discounts or credits through authorization. Test tax rounding and free supplies separately.

Migration — No. See RECOVERY.md before rollout.

Affected objects — bmr_orderdocumentrecord, sales_orders_salesorderline.

Retest — test_dispatch_invoice, test_release_trace.

Dependencies and compatibility — Finance policy and invoice editor. Medium to high risk for existing rounding conventions.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## FIN-02 · High · Locked invoice can be replaced after dispatch

Status **VERIFIED**

15 December reassessment - The current full suite includes the final protected snapshot change. A restored confirmation produced one immutable v1 invoice of 106. Deployed reissue policy remains a separate decision.

Implementation paths - bmr/views.py, bmr/models.py, tests/test_dispatch_invoice.py.

Implementation and evidence — Version and shipment guards protect changes. Dispatch writes the current invoice into DocumentRevision and stores its identity in the immutable shipment event. test_dispatch_invoice covers shipment lock and amendment controls. test_controlled_cancellation_keeps_snapshot and test_zero_total_and_dispatched_replacement_are_rejected passed. Deployed client reissue behavior remains a UAT item.

Root cause and audit baseline — Synthetic. After confirmation, set the fixture production record to locked and in_records. The same authorized actor saved a replacement object with only a changed flag. HTTP 200 left the invoice COMPLETED. The code exempts invoices from the lock, defaults to COMPLETED and uses update_or_create.

Baseline source locations — bmr/views.py:1595 OrderDocumentSaveView.post, bmr/models.py OrderDocumentRecord

Regression scenario — Use DSP-01 fixture, then POST doc_type INVOICE and synthetic replacement data through OrderDocumentSaveView. Refresh the document and compare with the pre-dispatch snapshot.

Impact — The only saved evidence for a dispatched invoice can change after shipment.

Required change and acceptance criteria — Validate on save. Freeze the exact issued invoice revision and link it to shipment. Require a numbered correction or credit and retain the original. Add optimistic concurrency and an audit trail.

Migration — bmr 0008, audit 0003. See RECOVERY.md before rollout.

Affected objects — bmr_orderdocumentrecord, bmr_documentrevision, bmr_orderdispatchauditlog.

Retest — test_dispatch_invoice, qa_isolated_suite restore.

Dependencies and compatibility — FIN-01, dispatch records and finance sign-off. High implementation risk for corrections and existing document imports.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.

## DB-01 · High · Runtime schema does not match the checkout

Status **BLOCKED**

15 December reassessment - Technical mismatch plus approval blocker. 161 existing versus 170 synthetic steps. Require explicit owner authorization for a representative upgrade and existing database rollout.

Implementation paths - users 0005, permissions 0041 and 0042, hrms 0002, five additive migrations listed in FINAL_PERMISSION_REVIEW.md.

Implementation and evidence — The full chain applies to disposable PostgreSQL. Existing development remains at the inspected schema. Requires controlled deployment and recovery signoff. No existing database was migrated.

Root cause and audit baseline — Development. 161 of 165 recognized migrations applied. Both new user fields, the page-access table and two HR tables are absent. The fourth pending step is SEC-01. Thirteen active users exist.

Baseline source locations — users/models.py User, users/migrations/0005_user_page_access_configured_user_role.py Migration, permissions/migrations/0041_userpageaccess.py Migration, hrms/migrations/0002_employeeshiftassignment_hrmscompanysettings_and_more.py Migration

Regression scenario — Compare MigrationExecutor.migration_plan to graph leaves and inspect information_schema for users_user.role, page_access_configured, permissions_userpageaccess, hrms_employeeshiftassignment and hrms_hrmscompanysettings.

Impact — ORM reads expecting the new fields can fail across authentication and HR. Synthetic model tests cannot certify the current database.

Required change and acceptance criteria — Hold deployment. Obtain approval for schema rehearsal, recovery verification and role comparison on an isolated clone. Require zero pending migrations and a compatible rollback plan before deployment.

Migration — Four original and five additional steps. See RECOVERY.md before rollout.

Affected objects — django_migrations, users_user, permissions_userpageaccess and HR tables.

Retest — qa_isolated_suite restore.

Dependencies and compatibility — SEC-01 and backup rehearsal. High risk from access and data transformations.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## SEC-01 · High · Pending migration converts scoped roles to global defaults

Status **IN PROGRESS**

15 December reassessment - 13 accounts rechecked. Nine former fallback candidates, three existing global administrators. Customer administrator and IT security must approve the account matrix.

Implementation paths - permissions/migrations/0042_migrate_existing_users_page_access.py, tests/test_page_access.py.

Implementation and evidence — Pending permissions 0042 preserves all grants and memberships. test_page_access exercises preservation, including an explicit scoped SUPER_ADMIN without promotion or new company membership. See PERMISSION_MATRIX.md. Explicit page grants and the disposition of any installations that previously converted require administrator review.

Root cause and audit baseline — Source and read-only simulation. Company and store role names are combined per user. SUPER_ADMIN would set global is_superuser. No new promotion matched in development. Nine of 13 active users have no recognized mapping and would receive dashboard and self-service view defaults with page access configured.

Baseline source locations — permissions/migrations/0042_migrate_existing_users_page_access.py:6 migrate_existing_users and permissions/page_registry.py:500 get_role_defaults

Regression scenario — Project the active role union by user using the migration conditions. Count unmatched non-superusers and scoped SUPER_ADMIN roles. Compare FALLBACK_DEFAULTS and per-company permissions. Do not execute the migration.

Impact — Access loss or unintended expansion across companies. Actual loss depends on prior entitlements.

Required change and acceptance criteria — Require a signed before-and-after matrix per user, company and store. Keep scoped grants scoped. Separate global elevation from data conversion and freeze the mapping for review.

Migration — Revised pending permissions 0042. See RECOVERY.md before rollout.

Affected objects — users_user, permissions_userpageaccess, companies_companymembership, stores_storemembership.

Retest — test_page_access.

Dependencies and compatibility — DB-01 and business role owners. High change risk. Rehearse inactive and multi-role memberships.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## SEC-02 · High · Database and media artifacts tracked in Git

Status **IN PROGRESS**

15 December reassessment - All seven originals were retained and no longer tracked in the index. History and backup custody require separate approval and review.

Implementation paths - .gitignore, seven staged paths in CHANGES.csv.

Implementation and evidence — Seven archive paths were removed from the index only and ignored. File hashes remained equal. Earlier commits, downstream checkouts, access review and any required credential rotation are outside this change.

Root cause and audit baseline — Git lists all seven paths. HEAD contains a 1,781,454-byte SQL file and 33,481-byte media archive. Contents, external exposure and production origin were not established.

Baseline source locations — Repository root backup_cmhp_new_dev.sql, backup_cmhp_new_dev.sql.gz, backup_cmhp_new_dev_phase1.dump, cmhp_code.tar.gz, media.zip and backend/backup_before_records_dispatch.dump, backend/backup_cmhp_new_dev_before_task.dump. Git index and HEAD tree

Regression scenario — Use git ls-files and git ls-tree -rl HEAD on those names. Inspect repository access logs through an authorized owner without distributing archive contents.

Impact — Repository readers may receive confidential data or environment material.

Required change and acceptance criteria — Restrict distribution pending classification. Review access and archive custody. Move future backups into controlled encrypted storage and add commit checks. Handle any exposure through an approved response plan.

Migration — No. See RECOVERY.md before rollout.

Affected objects — repository index and retained archives.

Retest — compare file hashes and git ls-files.

Dependencies and compatibility — Security, data owner and backup owner. High risk for any history remediation. No files or history were changed.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## SEC-03 · High · Audit and inventory tables rely on application write discipline

Status **IN PROGRESS**

15 December reassessment - Guard tests cover eight triggers and denial of raw event mutation. Prove runtime role restrictions, retention and recovery independently.

Implementation paths - audit/migrations/0003_protect_ledger_history.py, tests/test_dispatch_invoice.py.

Implementation and evidence — audit 0003 installs eight table guards. Synthetic raw update and delete were denied. Down and up retained the test row. This does not protect against database owners, TRUNCATE or compromised backup access.

Root cause and audit baseline — Development connection has UPDATE and DELETE on audit_auditlog and UPDATE on stock_movements_stockmovement. No noninternal trigger protects those three tables. A batch decision modification trigger is separately enabled. The inventory models restrict normal instance changes.

Baseline source locations — audit/models.py:8 AuditLog, stock_movements/models.py StockMovement and MaterialIssueMovement

Regression scenario — Read has_table_privilege and pg_trigger for the three relations. Compare model save and delete restrictions with queryset and database permissions. No mutation is required.

Impact — Privileged accidental changes can undermine evidence and stock reconciliation. Production permissions remain unknown.

Required change and acceptance criteria — Use separate least-privileged runtime and administration roles, append-only controls and independently retained audit evidence. Validate maintenance and error correction procedures.

Migration — audit 0003. See RECOVERY.md before rollout.

Affected objects — eight tables listed in RECOVERY.md.

Retest — test_dispatch_invoice and isolated reverse and reapply.

Dependencies and compatibility — Database administration and retention policy. High risk for legitimate maintenance operations.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## SEC-04 · Medium · Transport security depends on environment overrides

Status **IN PROGRESS**

15 December reassessment - Offline middleware test and eight negative settings checks passed. Staging proxy, TLS and cookies remain unverified.

Implementation paths - config/settings/production.py, .env.example, scripts/qa_transport.py.

Implementation and evidence — Production settings require HTTPS, HSTS, secure session, CSRF and refresh cookies and explicit allowed origins. Proxy header trust is opt-in. qa_transport.py passed offline middleware and eight negative settings checks. Live TLS and proxy behavior remain unverified.

Root cause and audit baseline — Source. DEBUG is off and allowed hosts are required. SSL redirect, secure session, CSRF and refresh cookie defaults are false, HSTS defaults to zero. Actual edge and production settings were not available.

Baseline source locations — backend/config/settings/production.py:23–30 production settings

Regression scenario — Review resolved settings and proxy controls in an authorized staging deployment. Check secure flags without printing tokens.

Impact — An incomplete deployment may lack transport protection for user sessions.

Required change and acceptance criteria — Define secure deployment defaults and verify the trusted proxy, cookies, TLS and HSTS rollout in staging.

Migration — No. See RECOVERY.md before rollout.

Affected objects — production settings only.

Retest — qa_transport.py.

Dependencies and compatibility — Infrastructure team and proxy topology. Medium risk of redirect loops or login disruption.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## PERF-01 · High · Concurrent searches exceed the one-second target

Status **IN PROGRESS**

15 December reassessment - See FINAL_PERFORMANCE_REPORT.md for ORM plans, alternative predicates and concurrency. Synthetic bursts cannot establish operational capacity.

Implementation paths - products/views.py, products/serializers.py, catalog/views.py.

Implementation and evidence — ProductListCreateView fetches distinct revision states for the page and uses Exists when filtering by QA status. Catalog listing removes redundant DISTINCT. All 555 measured requests succeeded. All three 100-worker targets missed. See PERFORMANCE.md.

Root cause and audit baseline — Synthetic. At 100 simultaneous requests product P95 was 2541.7 ms and material P95 was 1988.6 ms. HTTP 200 for all 370 measured calls. One burst per level with setup excluded from latency. Shared host contention possible.

Baseline source locations — products/views.py:69 ProductListCreateView.get_queryset and catalog/views.py:311 MaterialListCreateView.get_queryset

Regression scenario — Seed 4,000 products and 15,000 materials. Force-authenticate a synthetic administrator, warm connections, synchronize 10, 25, 50 and 100 requests for search=9999 and page_size=25. See performance report.

Impact — Search may slow under load. These measurements cannot isolate database time from Python and scheduling.

Required change and acceptance criteria — Repeat under a representative server and query mix. Profile SQL, serialization, connection waits and worker saturation. Add targeted search indexes only if measured plans justify them.

Migration — No. See RECOVERY.md before rollout.

Affected objects — catalog_material, products_product, formulas_formularevision.

Retest — test_products, qa_isolated_suite search.

Dependencies and compatibility — Deployment sizing and representative data. Medium risk of unnecessary indexes or excess connections.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## PERF-02 · High · Live tracking loads the company history before filtering

Status **IN PROGRESS**

15 December reassessment - React confirmed the live row and refreshed both views. Large dispatch histories, deep pages and memory still need testing.

Implementation paths - bmr/views.py, dispatch/DispatchPage.jsx.

Implementation and evidence — Tracking uses SQL filtering, Exists, pagination and related loading. DispatchPage consumes pages. Chrome verified inclusion before and exclusion after confirmation. A large historical tracking benchmark remains outstanding.

Root cause and audit baseline — Source. Builds a set of all dispatched IDs, materializes sales orders with prefetched lines, loads statuses and iterates invoice JSON before returning results. Synthetic 1,001-order sparse-company search required 11 queries. A separate 101,001-row ID sort took 267.369 ms before model hydration.

Baseline source locations — bmr/views.py:1853 DispatchTrackingListView.get, especially lines 1875–1895

Regression scenario — Inspect so_list and the position of the search and pagination logic. Compare the tracking endpoint with selective search across increasing histories in synthetic QA.

Impact — Cost grows with historical volume and multiple concurrent users can amplify memory demand.

Required change and acceptance criteria — Move company-scoped exclusions and filters to SQL. Page stable order IDs first, then fetch related data only for that page. Measure query count, peak memory and response equivalence.

Migration — No. See RECOVERY.md before rollout.

Affected objects — sales_orders_salesorder, bmr_dispatchrecord, bmr_productionorderstatus.

Retest — test_dispatch_invoice, qa_isolated_suite browser.

Dependencies and compatibility — DSP-02 and reporting semantics. Medium to high risk of changing result ordering or totals.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## DB-02 · Low · Legacy storage allocation is dominated by indexes

Status **BLOCKED**

15 December reassessment - Environmental blocker. Four observed groups showed zero scans over an unknown window. Require a representative observation cycle, DBA dependency review and approved maintenance window.

Implementation paths - No index change. Read-only pg_stat_user_indexes review.

Implementation and evidence — Reviewed read-only index allocation and counters. Preserve indexes until representative workload and statistics reset dates are available. Zero observed scans cannot justify dropping an index.

Root cause and audit baseline — Development. MaterialIssueMovement has four rows, 8,192 heap bytes and 14,401,536 index bytes across nine indexes. Material has 46 rows, 8,192 heap bytes and 3,153,920 index bytes. The totals do not prove bloat.

Baseline source locations — stock_movements/models.py MaterialIssueMovement.Meta and catalog/models.py Material.Meta

Regression scenario — Compare pg_relation_size, pg_indexes_size and pg_total_relation_size and inspect index definitions and utilization over a representative period.

Impact — Potential maintenance overhead. No immediate capacity problem was established.

Required change and acceptance criteria — Measure index occupancy, use and historical churn before considering maintenance. Preserve uniqueness and foreign key coverage.

Migration — None applied. See RECOVERY.md before rollout.

Affected objects — PostgreSQL catalog statistics.

Retest — compare index size, scan counters and representative plans.

Dependencies and compatibility — Database administrator. Low investigation risk. Any rebuild requires separate approval.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## TEST-01 · Medium · Migration-dependent tests and old failures need separate baselines

Status **IN PROGRESS**

15 December reassessment - Migration-backed regression now includes the last invoice change. No line/branch coverage measurement or full operator acceptance yet.

Implementation paths - scripts/qa_isolated_suite.py, scripts/qa_frontend.py, backend/tests.

Implementation and evidence — scripts/qa_isolated_suite.py builds a fully migrated test cluster. Tests now check audit deltas while preserving earlier events. See suite evidence and remaining workflow gaps. Line and branch instrumentation was unavailable.

Root cause and audit baseline — October log recorded six failures and 67 errors, including repeated foreign-key truncation errors. Fresh model-only QA omitted a trigger and example container fixtures. Two trigger tests failed and six receiving tests errored. All six passed with synthetic BAG. Development has the trigger but no BAG.

Baseline source locations — backend/tests/test_batch_quality.py:565 and :583 raw trigger tests, backend/tests/test_receiving.py:651 GoodsReceiptContainerAndInvoiceReferenceTests.setUp, _audit_backend_tests.log

Regression scenario — Run these classes first against a model-only isolated schema and then compare the migration-defined prerequisites. Inspect receiving/migrations/0004_seed_example_container_types.py and quality/migrations/0008_batchqualitycase_coa_uniqueness_and_trigger.py. No migrations were applied.

Impact — A partial run can disguise schema regressions or create misleading failures. Old failures cannot be assumed resolved.

Required change and acceptance criteria — Create explicit fixtures, separate schema-parity tests and use a separately approved migration-complete QA baseline. Re-run the full suite including transaction tests with line and branch coverage.

Migration — Uses all 170 migrations. See RECOVERY.md before rollout.

Affected objects — django_migrations.

Retest — qa_isolated_suite.py.

Dependencies and compatibility — DB-01 and test infrastructure. Medium risk of masking real failures if assertions are weakened.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## ARCH-01 · Medium · Client release identity is uncertain

Status **BLOCKED**

15 December reassessment - Release provenance blocker. Both digests reproduced. Release owner must sign the repository, final commit, build inputs and exact deployment artifact. No deployment inspected.

Implementation paths - frontend-junior package and scripts/qa_frontend.py.

Implementation and evidence — Built and tested frontend-junior. The company selector now retains numeric company IDs beyond the two legacy aliases. Local state keys still assume two companies, so test tenant switching before adding other companies. The deleted legacy tree was left untouched. Deployment owner must attest artifact and release origin.

Root cause and audit baseline — 229 tracked frontend files were already absent when checked in this audit. Git retains the 26-path client. The available client declares 43 paths including dispatch and invoice screens. Only the latter was tested.

Baseline source locations — frontend/src/routes/AppRoutes.jsx at HEAD 505f560 and frontend-junior/src/routes/AppRoutes.jsx AppRoutes

Regression scenario — Compare git diff --name-only with both Git tree route definitions and inspect deployment build paths.

Impact — A deployment may select an unintended UI or test the wrong access model.

Required change and acceptance criteria — Confirm the authoritative client and build commit. Pin the release manifest and test its route and API contracts. Preserve existing working-tree decisions.

Migration — No. See RECOVERY.md before rollout.

Affected objects — frontend-junior sources, lock file and bundle.

Retest — qa_frontend.py.

Dependencies and compatibility — Release owner. Medium risk of building an unintended client.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## ARCH-02 · Medium · Shared handlers have overlapping URLs and interdependent modules

Status **IN PROGRESS**

15 December reassessment - Alias scope tests and actual client calls exercised shared handlers. Route consumers and cyclic dependencies still require review.

Implementation paths - bmr/urls.py, bmr/views.py, quality/document_services.py.

Implementation and evidence — Retained compatibility mounts. Canonical quality services replace independent attachment decisions. test_all_dispatch_aliases_deny_nonmember covers four mounts. QC slip authorization tests also cover aliases. Remaining reciprocal imports and unknown external consumers prevent route removal without further evidence.

Root cause and audit baseline — 404 patterns resolve to 273 handler names. BMR accounts for 144 paths under four mounts. QC slip URLs also have aliases. Reciprocal imports exist between BMR and quality, receiving and purchasing, sales and batch plans. No alias-specific permission failure was demonstrated.

Baseline source locations — backend/config/urls.py:18–21 and apps/bmr/urls.py, apps/quality/qc_slip_urls.py, bmr/views.py and quality/batch_quality_services.py

Regression scenario — Group API_PATHS.csv by handler and compare IMPORTS.csv in both directions. Trace the separate order and batch approval implementations.

Impact — Control changes can diverge across workflows. Shared URLs alone do not imply a bypass.

Required change and acceptance criteria — Centralize decision logic, establish canonical paths and test identical scope and authorization on supported aliases. Inventory consumers before deprecation.

Migration — No. See RECOVERY.md before rollout.

Affected objects — URL resolver, permissions and shared services.

Retest — test_p0_dispatch_qc, test_dispatch_invoice.

Dependencies and compatibility — API clients, legacy integrations and QA. Medium change risk.

Negative tests — Verify the affected scope independently on isolated QA, compare with the baseline and confirm no unintended change to access or historical data.

## QA-03 · High · Same operator can record QC and final QA approval

Status **IN PROGRESS**

15 December reassessment - Same-actor approval returned 400. Independent QA succeeded. Universal segregation remains a conservative assumption awaiting company QA approval.

Implementation paths - quality/batch_quality_services.py, tests/test_batch_quality.py.

Implementation and evidence — Independent QC and QA actors enforced universally. Same-actor refusal and successful independent release exercised. No configurable exception policy was established. Confirm company policy before rollout.

Root cause and audit baseline — Synthetic. The fixture operator with both permissions approved QC and QA on one case. The QA service checks outcome and prior release but does not compare the decision maker. Role separation in production was not verified.

Baseline source locations — quality/batch_quality_services.py:55 record_qc_decision and :93 record_qa_release, quality/batch_quality_views.py:146 and :171

Regression scenario — Grant both fixture permissions in QA. Use the same actor for QC and QA with fresh versions. Inspect decided_by on both records.

Impact — Independent review is not enforced by this service when duties overlap.

Required change and acceptance criteria — Have the quality owner formalize separation requirements and approved exceptions. Enforce the signer rule at decision time, record the justification and test dual-role users.

Migration — No. See RECOVERY.md before rollout.

Affected objects — quality_batchqualitydecision.

Retest — test_batch_quality, qa_isolated_suite browser.

Dependencies and compatibility — Role design and shift coverage. Medium risk of work stoppage without an independent approver.

Negative tests — Repeat with unauthorized and cross-company actors, two simultaneous requests, stale versions and retries. Assert no unauthorized changes and reconcile the ledger and audit trail.
