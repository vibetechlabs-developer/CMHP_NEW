# CMHP ERP · Final remediation and pilot assessment

15 December 2026 · D:/CMHP_NEW · master · 505f560bff4361c6c331807d3cd923d3bb5f640b

## Decision

**NOT READY FOR PRODUCTION. Withhold a live customer pilot.** An isolated demonstration using synthetic data is appropriate. The evidence does not establish that historical lots are traceable, that the disputed dispatch is legitimate or that QA can complete a recall and verify CAPA effectiveness. A live trial with real stock or customer documents would expose those gaps.

The [final register](FINAL_FINDINGS_REGISTER.md) covers all 25 original findings. Four controls are verified in QA, 17 remain in progress and four are blocked. These counts use the original acceptance conditions. A partial improvement, including the new return guard, does not close an entire finding.

|Severity|Verified|In progress|Blocked|
|---|---|---|---|
|Critical|DSP-01, QA-01, INV-02|FG-01, QA-02, INV-01, INV-03, DSP-02|None|
|High|FIN-02|COA-01, BMR-01, FIN-01, SEC-01, SEC-02, SEC-03, PERF-01, PERF-02, QA-03|DSP-03, DB-01|
|Medium|None|SEC-04, TEST-01, ARCH-02|ARCH-01|
|Low|None|None|DB-02|

## What changed this cycle

The initial inspection matched all 73 non-archive hashes in the earlier manifest. The last invoice snapshot had a targeted 50-test run after the previous full suite. This cycle repeated the complete suite including the snapshot. It also exposed a second release route for material returned from production.

A synthetic stock poster without a QC decision grant submitted an unused return with no reason. The disposition endpoint accepted it and recorded RELEASED_USABLE. The service now verifies stock posting rights, company scope and decision evidence, and requires the existing incoming QC decision permission for usable release. Only unused material matching custody and a single eligible receipt can be released. The service locks the source movement, rechecks eligibility and records the reason and receipt ID. Split, defective, held and untraceable material cannot be automatically released by this route. Quarantine retains the posting and company scope checks and requires a reason. No entitlement was assigned or converted. This conservative rule needs customer QA and store owner review before rollout.

Only backend/apps/stock_movements/services.py and the new backend/tests/test_return_release.py changed in application and test source this cycle. No additional migration was created. Prior staged changes, 229 legacy frontend deletions, the active client, all seven on-disk archives and prior audit and remediation artifacts were preserved. The older CHANGES.csv remains the starting manifest. See [test evidence](FINAL_TEST_EVIDENCE.md) for the two file digests.

## Blocked decisions

|ID and type|Code and data affected|Required resolution|
|---|---|---|
|DSP-03 · historical evidence and customer approval|bmr/views.py, bmr_dispatchrecord, bmr_orderdispatchauditlog, sales_orders_salesorder and quality_finishedgoodsallocation|X1 links to DRAFT with DISPATCHED stage, blank batch, one confirmation event and zero linked documents or allocations. Customer Sales, Stores and QA must reconcile signed originals. Any corrective entry requires separate approval.|
|DB-01 · technical and approval|Django migration ledger and user, permission, HR, inventory, BMR and audit tables|161 steps applied locally against 170 in clean QA. Obtain DBA, customer and change-owner approval for a representative upgrade rehearsal, recovery and separately authorized rollout.|
|DB-02 · measurement environment|PostgreSQL index catalog, catalog materials and issue ledger|The largest observed group consumed 14,401,536 index bytes. A counter snapshot cannot establish redundancy. A DBA must approve representative observation, dependency analysis and any eventual maintenance.|
|ARCH-01 · deployment provenance|Legacy frontend tree, frontend-junior lock and build inputs|The local client digests reproduced. The release manager must attest the canonical source, commit, built artifact, deployment configuration and customer target. No deployment was accessed.|

## Retest summary

The final run passed **2,350 Django tests** with no skips and **329 frontend tests**. The Vite build, Chrome dispatch workflow, offline transport checks and isolated backup recovery passed. A restored PostgreSQL cluster with 170 applied migrations produced one dispatch and one invoice snapshot for ten confirmation requests. Competing withdrawals produced one 40-unit issue against 60 available. Two authorized return decisions credited one unit once, leaving 21. The integrated 50-unit shipment reconciled to 1,060. A subsequent synthetic rejection retained the link to one customer and blocked release. No complete recall or CAPA closure was demonstrated.

All 555 final timed requests returned HTTP 200. The three views met their targets through 50 workers. At 100 workers product search missed the 1,000 ms goal at 1,178.5 ms P95. Material search measured 858.7 ms against 1,000 ms and material detail measured 488.8 ms against 500 ms. All three exceeded their goals under the earlier contended run. Keep PERF-01 open.

## Priority order for reassessment

1. Resolve or formally segregate all 42 historical receipt exceptions, four unlinked issues and X1 under signed controls. See [historical reconciliation](HISTORICAL_DATA_RECONCILIATION.md).
2. QA must confirm release and return policy, specification evidence, signatures, investigation, CAPA, mixed-lot recall and stock disposition. See [workflow verification](PHARMA_WORKFLOW_VERIFICATION.md).
3. Review all 13 account projections and agree on permissions, schema change and recovery. See [permission and migration review](FINAL_PERMISSION_REVIEW.md).
4. Validate the release artifact, external media and transport controls, authorization boundaries and representative capacity. See [performance report](FINAL_PERFORMANCE_REPORT.md) and [pilot gates](PILOT_READINESS_CHECKLIST.md).

All development inspection was read only. All database writes, concurrency challenges and restore work used isolated synthetic clusters. No production database, business migration, deployment, commit, push, historical correction or Git history change was involved. This assessment is engineering evidence and does not certify regulatory compliance.
