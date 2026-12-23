# Production readiness decision

**NOT READY** · 14 December 2026 · Git 505f560

These are conservative engineering assurance scores, not test pass percentages, validated compliance scores or a statistical model. Each category uses five dimensions worth 20 points each. D is design evidence, P is positive-path evidence, N is negative and concurrency controls, I is integrity and traceability, O is operational validation. A dimension receives 0 for missing evidence or a demonstrated failure, 5 for limited evidence, 10 for partial coverage, 15 for substantial bounded evidence and 20 for independently demonstrated target coverage. Critical failures override scores.

|Category|D/P/N/I/O|Score / 100|Evidence, failed checks and residual risk|
|---|---|---:|---|
|Functional correctness|15/15/5/5/0|40|Core suites pass in synthetic QA. Dispatch, approval and invoice counterexamples remain. Full browser and finance journeys outstanding.|
|Database integrity|15/15/10/5/0|45|298 clean FK checks and matched movement quantities. DB-01 schema drift, DSP-03 contradiction and migration-trigger parity unresolved.|
|Scalability|10/10/5/5/0|30|Large synthetic counts achieved. Sparse repeated fixtures and high-concurrency latency limit confidence. No combined workload.|
|Performance|10/15/5/5/0|35|Import query bounds and search probes. Both 100-worker P95 values missed target. No production profiling.|
|Security|10/15/0/5/0|30|Auth and permission suites passed. INV-01 failed, SEC-01 to SEC-04 remain open.|
|Inventory accuracy|10/15/5/0/0|30|Two-writer cap worked. Missing lot evidence and rejected-batch posting defeat end-to-end assurance.|
|Production safety|10/10/0/0/0|20|Numbering and structured BMR tests passed. FG-01 and DSP-02 prevent release.|
|QC/QA controls|10/10/0/0/0|20|Version conflict test worked. Order release, retest propagation and COA counterexamples failed.|
|API reliability|10/15/0/5/0|30|404 patterns catalogued. Duplicate HTTP success and invoice overwrite demonstrated. No full deployed contract test.|
|Backup and recovery|5/0/0/0/0|5|Artifacts exist. No verified restore, retention, RPO, RTO or media consistency evidence.|

## Decision conditions

Prioritize controls that stop unauthorized release, loss of lot traceability and duplicate dispatch. Re-run the negative cases independently against the intended build and migration-complete synthetic environment. Verify role conversion, restore integrity, load targets and finance reconciliation before reviewing readiness again.

This assessment establishes material release blockers for the reviewed checkout. It does not establish that production experienced an incident. No production database, operational backup restore, regulatory certification or live pharmaceutical process was examined. See [test scope](TEST_EVIDENCE.md) and [remediation plan](REMEDIATION_PLAN.md).
