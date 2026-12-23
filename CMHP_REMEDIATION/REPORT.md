# CMHP Pharmaceutical ERP remediation and production readiness

14 December 2026 · D:/CMHP_NEW · master at 505f560bff4361c6c331807d3cd923d3bb5f640b

## Decision

**Do not deploy this checkout.** The remediation changed release, inventory, dispatch, document, security and search controls and added repeatable synthetic tests. Recorded functional improvements are substantial, but the release acceptance criteria are not fully satisfied. No production database was accessed. No business database was migrated or written to. Nothing was deployed or committed. This report makes no GMP certification or validation claim.

The [25-item register](REGISTER.md) retains the audit’s 8 critical, 12 high, 4 medium and 1 low findings. Four controls are verified in isolated QA, 17 findings are in progress and four depend on external decisions or historical evidence. Passing subtests are distinguished from completion of a broader finding. In particular, demonstration of an individual trace does not establish complete historical provenance.

|Disposition|IDs|Meaning|
|---|---|---|
|Verified in QA|DSP-01, QA-01, INV-02, FIN-02|Duplicate prevention, mandatory order-release evidence, missing-status quarantine and prevention of issued invoice replacement passed the documented scenarios.|
|Critical work still in progress|FG-01, QA-02, INV-01, INV-03, DSP-02|Complete signed BMR semantics, investigation and disposition, inspection specification policy, historical lot reconstruction and mixed-shipment evidence remain unproven.|
|Other work in progress|COA-01, BMR-01, FIN-01, SEC-01, SEC-02, SEC-03, SEC-04, PERF-01, PERF-02, TEST-01, ARCH-02, QA-03|See the per-finding acceptance conditions and evidence. Some decisions need operational review, further testing or validation outside this workstation.|
|Blocked|DSP-03, DB-01, DB-02, ARCH-01|Historical shipment evidence, existing schema rollout, a representative index usage window and verified release identity are unavailable or outside the approved changes.|

The [prioritized plan](PRIORITIES.md) identifies reviewers and required evidence. First reconcile the contradictory dispatch and historical lot provenance, verify signature and exception rules, and complete the permission review. Require an independently witnessed critical regression before reassessing release.

## Phase record

|Phase|Implementation and measured evidence|Residual decision|
|---|---|---|
|0 · Preservation|Saved the source checkpoint before edits. Kept the pre-existing legacy frontend deletions. Inspected a DRAFT order marked DISPATCHED with a blank batch and no matching allocation or order document. The earlier synthetic race had produced ten dispatches.|No trustworthy origin was established for the development row. Preserve it for investigation.|
|1 · Release|Quality services enforce independent actors, current decision history, version checks, COA and packaging prerequisites. BMR views validate order coverage. COA file checks cover integrity and expiry. A retest invalidates release flags. The integrated test blocks allocation during a hold.|The two-person rule is applied across companies. Signed evidence standards, exceptional workflows and recall handling need QA review.|
|2 · Inventory|Receiving dates flow through serializers and InwardStockModal. Stock posting uses current submitted inspection evidence, store and company authorization, FEFO and persisted receipt splits. A 20-unit test takes 12 then 8. Two concurrent withdrawals cannot both spend 40 from 60.|All 42 inspected receipt movements had blank lot references. Of these 36 lacked quality status. No missing lot, inspection or date was inferred. Existing inventory can be unavailable until reviewed.|
|3 · Shipment|Confirmation serializes on the sales order, validates allocation coverage, freezes evidence and links shipment lines to reservations. The archive and generic status endpoints cannot confirm a physical shipment. Ten concurrent confirmations leave one business event.|Assumes one shipment per order. Reconcile the historical inconsistency and approve partial shipment policy before operational use.|
|4 · Documents and finance|Expected versions, amendment reasons, revision snapshots, shipment locks and cancellation history protect JSON documents. Invoice matching compares product, quantity and price and rejects zero totals. A protected revision stores the exact dispatched invoice and points to its shipment.|Legacy descriptions, currency rounding, credit documents and complete electronic signature controls need separate acceptance. The legacy editor still uses binary floating point for some rounding.|
|5 · Migrations and permissions|The revised pending conversion preserves existing scope. Review covered 13 active accounts, including nine without recognized mappings. A scoped administrator regression confirms no global promotion. QA installed 170 migrations.|No automatic page assignment. Existing development schema and user records remain unchanged. Sites which already ran the old conversion require historical comparison.|
|6 · Security|Seven archives were untracked in the index and remain on disk. Eight PostgreSQL history triggers protect row updates and deletes. Offline transport checks rejected eight insecure configurations. A quality viewer cannot save invoices.|Review repository history exposure, storage permissions, privileged DB roles and proxy configuration before deployment.|
|7 · Architecture and performance|Dispatch filters and pages in SQL. Product listings fetch QA states for visible IDs, while QA filters use correlated predicates. Numeric company IDs are preserved. Four dispatch mounts were checked for nonmember access. No indexes were removed.|All three timed views failed the 100-worker goal. The legacy client identity and route retirement plan remain open.|
|8 · QA and recovery|Fresh migration-backed suites, headless Chrome, a linked supplier-to-shipment workflow, restored-database races and the offline middleware check ran locally.|Use staging to validate the exact release package, full operator journeys, infrastructure, media recovery and independent review.|

## Test results

* The first full Django run had 27 errors. Twenty-three tests attempted to delete protected audit events and four reset their store role without the required QC permission. The tests now compare events after a baseline ID or seed a genuinely missing legacy event. The inventory fixtures explicitly provision their required scope. Database guards remained active.
* The next full run passed 2,337 tests. A later full run passed 2,345. The most recent full run passed all 2,347 with zero skips. It began before the final invoice snapshot was added. The final dispatch invoice snapshot change received a separate 50-test regression covering dispatch, permissions, legacy readiness and the integrated release trace. Those 50 passed. Counts overlap and should not be added together.
* Frontend runs initially exposed two stale payload assertions and later an intermittent GST selection failure under contention. The final unmodified-timeout run passed 329 tests across 64 files. Vite built successfully. Earlier builds warned of chunks larger than 500 kB. No installed frontend or existing dist directory was replaced.
* Headless Chrome used a temporary profile against a local Django server, real authentication, the React DispatchPage, page grants and Axios. It clicked the confirmation dialog, retrieved updated tracking and replayed confirmation. Material issue, quality, cross-company denial, BMR amendment and history steps were browser HTTP requests. This was not a complete manual click-through of every screen. Chrome ran before the last invoice snapshot addition.
* The [workflow evidence](WORKFLOWS.md) details coverage and limits. The integrated test reconciled an issue of 5 to consumption of 5, a finished allocation and shipment of 50, a zero free balance and an invoice of 1,060. The independent restore fixture uses different quantities. The final restored database produced one B12 shipment for 10 units, one audit event and a protected invoice version 1 totaling 106.
* No line or branch percentage was measured. The available environment lacks the coverage package. The runner uses fast synthetic password hashing, a disposable secret and local email storage. Throughput excludes realistic login costs.
* [Performance measurements](PERFORMANCE.md) show that at 100 workers the product list reached 1,397.2 ms P95, material list 1,009.7 ms and material detail 657.8 ms. At 50 workers the same measurements were 509.9, 578.4 and 404.3 ms. A single local burst cannot establish capacity.

## Reproduction and change control

Run these from the project root on the QA workstation. The backend runner requires local PostgreSQL binaries and verifies its temporary cluster before migration. Browser mode requires Chrome and the installed frontend dependencies. No command below targets a configured business database.

```powershell
venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py
venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py tests tests.test_release_trace tests.test_dispatch_invoice tests.test_p0_dispatch_qc tests.test_phase1_security
venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py browser
venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py restore
venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py search
venv/Scripts/python.exe -B backend/scripts/qa_transport.py
venv/Scripts/python.exe -B -u backend/scripts/qa_frontend.py
```

[Changed files](CHANGES.csv) lists 73 modified or new source, configuration, test and script files and seven retained archives removed only from tracking. It excludes the unrelated legacy client deletions and audit outputs. See [recovery and migration review](RECOVERY.md), [permission matrix](PERMISSION_MATRIX.md), [test output](EVIDENCE.txt) and [implementation register](REGISTER.md).

The QA frontend copy includes src, public, the lock file, package manifest, Vite config and index HTML. The input digest is `592130e219ed26dc876efd61c39074f42d982c52bf33fb65a2f5ac7954014d62`. The disposable build digest is `c1d730185888ea521fd3928f794791f7fa7c729323d26d900b05c7d68047bb65`. These are path-and-content digests from qa_frontend.py. The deployed release identity still needs confirmation. No production credentials, backups or customer records are included in this report.
