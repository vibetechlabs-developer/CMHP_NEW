# Prioritized remediation plan

**Approval draft. No intervention performed.** Use the [issue register](BUG_AND_RISK_REGISTER.md) for precise code references, reproduction procedures, impact and implementation risks.

|Order|Accountable lead|Scope and dependencies|Required exit evidence|
|---|---|---|---|
|0 · Contain|Quality head, operations and IT security|Withhold deployment. Independently reconcile shipment and QC evidence, classify archives and confirm the intended release client. DSP-03, SEC-02, ARCH-01.|Recorded disposition for the historical dispatch, archive custody review and approved release manifest. No silent data corrections.|
|1 · Establish baseline|Database owner, security and QA automation|DB-01, SEC-01, TEST-01. Sign off the company/store access matrix and recovery plan before a separately authorized migration rehearsal. Confirm the nine fallback accounts.|Restorable staging baseline, verified triggers, signed permission differences, compatible schema, fixture and full-suite evidence.|
|2 · Protect materials|Warehouse and QC owners|INV-01, INV-02, INV-03. Add scoped positive release, inspection evidence, verified receipt identity, expiry, lot allocations and return disposition. Review 36 missing statuses and 42 blank lot fields.|Viewers cannot decide. Unreleased and expired lots cannot be consumed. Every receipt-to-issue quantity reconciles. No inferred approvals.|
|3 · Enforce release|QA, manufacturing and backend leads|QA-01, QA-02, QA-03, COA-01, BMR-01, FG-01. Unify transitions and signed document revisions. Coordinate with phase 2 for traceability.|Absent QC, conflicting decisions, draft BMR, stale edits, pending COA, invalid signer and cancelled release all block finished stock. Retests suspend affected allocations.|
|4 · Make shipment atomic|Dispatch, inventory and database leads|DSP-01 and DSP-02. Design the shipment key and lock order immediately alongside phases 2–3. Final integration depends on authoritative lot state.|Ten and 100 simultaneous retries yield one confirmation, one business event and correct quantities. Mixed lots retain exact release references. A racing QA hold prevents shipment.|
|5 · Freeze financial evidence|Finance and application owners|FIN-01, FIN-02. Validate order-linked invoice lines, tax and rounding rules before the dispatch gate. Require corrections through retained revisions.|106 cannot become zero through rounding. Invalid and stale invoices fail. Issued originals survive correction. Sale, payment and ledger reconcile or the external interface is documented.|
|6 · Harden and validate|Security, platform and release QA|SEC-03, SEC-04, ARCH-02, PERF-01, PERF-02 and DB-02. Verify restricted runtime rights, secure cookie settings, route parity, pagination and resource use. Investigate storage only if justified.|Restore drill, full client/server regression, mixed-load evidence and signed release review. No unresolved critical failure or unexplained reconciliation difference.|

Phases are release dependencies, not time estimates. Dispatch concurrency work should begin as soon as the baseline is controlled. No go-live should occur between phases. Any data correction, migration, history operation, non-synthetic restore or production change requires its own approved procedure.

## Independent retest package

Retain synthetic fixture identifiers, source commit, schema manifest, software versions, per-request results and before/after aggregates. Assign retest to someone other than the implementer. Require a quality owner to review the failed cases, a warehouse owner to reconcile inventory and a finance owner to verify invoices. Document residual risks and rollback criteria before sign-off.
