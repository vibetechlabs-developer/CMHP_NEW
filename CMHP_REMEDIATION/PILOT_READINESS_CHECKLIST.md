# Controlled pilot checklist · 15 December 2026

**Decision: NO-GO for live customer data or physical pharmaceutical operations.** A supervised demonstration with disposable synthetic fixtures may proceed in isolation. It must not issue customer documents or authorize real stock, release, shipment or payment.

## Hard gates before a live pilot

|Gate|Owner and required approval|Evidence to attach|Current assessment|
|---|---|---|---|
|Historical shipment DSP-03|Customer Sales, Stores and QA|Signed reconciliation of X1 to original order, goods handoff, invoice, BMR, COA and shipment event. Approve any correction separately.|Blocked|
|Historical materials INV-02/03|Customer warehouse, QC and QA|Review all 42 receipts, including 36 missing decisions and six unsupported approvals. Match I1–I4 to originals. Review three evidence deficits. Document exclusion or controlled resolution.|Blocked|
|Release safety FG-01 and QA-01/02/03|QA head|Confirm independent actors, approved specifications, signed manufacturing evidence, approved yield limits, complete QC and packaging evidence. Witness simultaneous hold, release and shipment.|Partial|
|Returns and quarantine INV-01|Store and QA owners|Approve the combined issue posting, store QC and company scope for usable returns. Review evidence standard and split or defective return disposition. Verify no unauthorized reissue.|Partial|
|CAPA and recall|QA head and designated customer recall coordinator|Trace a mixed lot to every customer and storage location, record isolation, customer acknowledgment, recovery, root cause, corrective action, effectiveness evidence and closure. No live notification during drills.|Unverified|
|Documents and finance|Finance, QA and Production|Witness cancellation, controlled amendments, electronic signatures, archived invoice retrieval, tax rules and quantity reconciliation against source documents.|Partial|
|Database DB-01 and SEC-01|DBA, IT security, HR and customer change owner|Sign all 13 account rows, upgrade graph and rollback plan. Provide explicit written approval before any migration on an existing database.|Blocked|
|Security and continuity SEC-02/03/04|Infrastructure and security owners|Review archive history exposure, protected media access, restricted DB roles, trusted proxy headers, TLS and recovery including attachments. Measure recovery time and acceptable data loss.|Partial|
|Performance PERF-01/02 and DB-02|Operations and DBA|Reproduce representative searches, tracking, lists and writes under the agreed concurrency. Capture service percentiles, plans and resource data over a representative period.|Open|
|Release identity ARCH-01/02|Release manager and customer IT|Sign commit, dependency lock, artifact digest and canonical frontend. Validate supported aliases and external integrations. Ensure packaged configuration is correct.|Blocked|
|Independent verification TEST-01|Validation lead|Repeat all negative cases on the exact approved candidate. Attach deviations, risk acceptance and operator sign-off. No unresolved critical finding.|Open|

## Stop conditions and recovery

Stop on any unexplained stock discrepancy, approval bypass, incorrect tenant, unavailable historical version, duplicate dispatch, missing evidence or failed recovery. Suspend affected transactions under approved procedures, preserve logs and source records, quarantine affected items and notify the named internal owners through the customer's process. Do not delete or replay business transactions to repair a discrepancy. Require an authorized restoration or corrective-entry decision and independent reconciliation before resuming.

## Decision record

Pilot scope, tested release identifier, isolated environment, named accountable owners, outstanding exceptions, expiry of approval and review date must be recorded by the customer. No signatures or permissions are implied by this checklist. A passing software test is not GMP certification.
