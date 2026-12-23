# Reassessment gates

The sequence reflects patient safety and the risk of irreversible evidence loss. Each owner below is a proposed reviewer. No operational change has been authorized by this plan.

## 1. Stop unsafe release paths before any cutover

|Priority and findings|Reviewers|Acceptance evidence|
|---|---|---|
|P0 · QA-01, QA-02, QA-03, FG-01, COA-01|QA head and validation lead|Approve the universal two-person rule or supply reviewed stricter rules. Challenge every certificate export and storage path with expired, returned, changed, rejected and mismatched evidence. Verify isolation of released stock on a subsequent hold and document recall decisions after shipment.|
|P0 · INV-01 through INV-03|QC, Stores and production|Review the 42 historical movements with blank lot references, including 36 without quality status, against original receipt and inspection evidence. Keep unknown receipts blocked. Require a batch-plan link or an approved reconciliation step for order-only issues. Check ambiguous multi-lot returns separately. Demonstrate forward and reverse trace on mixed lots and partial returns.|
|P0 · DSP-01 through DSP-03|Sales, QA and Stores|Investigate the development DRAFT/DISPATCHED contradiction against signed sources. Confirm one shipment per order is acceptable. Verify mixed batches, aliases and repeated confirmation against physical custody and the shipment ledger. Any historical correction needs its own approved record.|
|P0 · DB-01, SEC-01|Database owner and access administrator|Review the migration graph, archive a recoverable pre-change snapshot, compare old and proposed access per user and approve scoped assignments. Reject automatic global promotion. No application cutover before a rehearsed upgrade and downgrade decision.|

## 2. Require evidence for document and financial closure

* BMR-01 and FIN-02 require Production, QA and Finance to retrieve the original, amended and cancelled versions through the release client. Confirm stale writes fail, the original reason and actor are visible and an issued shipment cannot be changed through alternate forms.
* FIN-01 requires Finance to reconcile positive and negative rounding, postage, tax schedules and old product descriptions against independently calculated examples. Reconcile order quantities, invoice data and dispatch lines across the same sample.
* SEC-02, SEC-03 and SEC-04 require infrastructure review of archive exposure, database ownership and retention privileges, external media access, TLS termination, cookie delivery, origins and proxy sanitization. Capture evidence from an approved staging deployment. Use DJANGO_TRUST_PROXY_HTTPS=True only behind a trusted proxy that strips incoming forwarding headers and sets its own scheme.

## 3. Prove release identity and capacity

* ARCH-01 and ARCH-02 require a deployment manifest identifying the reviewed commit, frontend-junior package lock and built artifact checksums. Compare active clients with route usage before deprecating any alias. Keep one authorization and transition implementation per business action. Separate remaining BMR and quality queries behind shared read-only selectors before retiring cyclic imports.
* PERF-01, PERF-02 and DB-02 require a representative isolated application server, agreed capacity, mixed searches and real paging depths. Retest at 10, 25, 50 and 100 workers. Require P95 under 500 ms for standard APIs and under 1 second for lists and searches. Verify count queries and related loading on large histories. Use approved extensions only after query-plan comparison.
* TEST-01 requires repeatable backend and frontend suites for the exact release artifact. Run the browser probe plus full user-interface journeys. Include negative authorization checks, stale writes, mixed batches, order holds, rejection investigation and documented disposition, backup media recovery and controlled restart.

Reassess only after all critical items have an independent witness and remaining exceptions have an accountable owner and documented release decision.
