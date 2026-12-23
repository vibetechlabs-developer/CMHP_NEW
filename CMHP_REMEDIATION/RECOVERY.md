# Schema and recovery record

## Scope and preservation

The development inspection was read only. No production connection was made. The assessed master checkout was 505f560bff4361c6c331807d3cd923d3bb5f640b. Its 229 prior tracked deletions under frontend were preserved. The pre-edit source checkpoint was created outside the repository at C:/Users/Admin/.codex/visualizations/2026/12/14/01a273b6-1057-7da2-9876-c41e435c00c2/CMHP-baseline-505f560.zip with 927 entries. SHA-256 was 693739e1871ca96b21e1887d64546fd2b58a94eedeb7511d873f3bf85a2de623. It is a source checkpoint, not a business database backup. Extract into a separate directory for comparison. Never overlay a working tree containing uncommitted changes.

## Reviewed migration graph

The observed local schema had 161 of the original 165 steps. The five additional migration files bring the clean synthetic installation to 170. The following is a review record, not authorization to deploy.

|Step|Result and compatibility considerations|
|---|---|
|users 0005|Adds user role and page access configuration. Legacy users start unconfigured. Validate access before any explicit assignment.|
|permissions 0041|Creates per-user page grants. Review uniqueness and user references. No automatic blanket grants.|
|hrms 0002|Creates shift assignment and HR settings structures. No invented history. Validate HR access separately.|
|permissions 0042|Depends on 0041, users 0005 and the initial companies and stores migrations. Preserves memberships and global flags. A previously applied copy will not rerun. Compare those installations with a trusted pre-change snapshot.|
|receiving 0007|Nullable dates on receiving_goodsreceiptline keep old rows readable. Missing dates do not authorize issuance.|
|stock_movements 0007|Quarantine default on stock_movements_lotqualitystatus and new stock_movements_issuelotallocation referencing receipt and issue movements. No historic split inference.|
|bmr 0007|Adds bmr_dispatchline linked to allocation, dispatch and BMR. Adds company/order uniqueness on bmr_dispatchrecord. Preflight duplicates and reference aliases before scheduling any DDL. If legitimate partial shipments exist, redesign the key before rollout.|
|bmr 0008|Versions on bmr_bmrdocument and bmr_orderdocumentrecord start at 1. Adds cancellation and bmr_documentrevision. Earlier unknown versions cannot be reconstructed.|
|audit 0003|After ledger and document tables exist, installs PostgreSQL guards on audit_auditlog, stock_movements_stockmovement, stock_movements_materialissuemovement, stock_movements_issuelotallocation, bmr_dispatchrecord, bmr_dispatchline, bmr_orderdispatchauditlog and bmr_documentrevision. Check maintenance procedures and database role privileges first.|

## Rehearsal and rollback

The QA runner generates a local SCRAM credential and a random port, verifies PostgreSQL data_directory against its temporary cluster, and isolates email and media. It migrates empty synthetic storage. The restore mode seeds order, quality, BMR, allocation and invoice fixtures before pg_dump -Fc. It creates qa_restore inside that cluster, runs pg_restore with exit-on-error, verifies database identity and runs Django checks. The final 723,996 byte rehearsal restored 170 migration rows. The subsequent dispatch created a version 1 protected invoice snapshot with a total of 106. The ten-request dispatch produced one B12 shipment, quantity 10 and one audit event. A material issue race produced one 40-unit allocation. The disposable archive was removed with the cluster. No production backup was created or inspected. Media restoration, infrastructure failover, RPO and RTO remain untested.

The trigger migration was reversed and reapplied in isolated QA with the test audit row preserved. A complete populated down migration was not attempted. Reversing schema steps could destroy revisions, allocations and permission data. Before a separately authorized rollout, freeze writes, verify a recoverable database and matching media snapshot, capture counts and balances, export access scopes, check duplicate keys and rehearse against a representative isolated data set. Restore into a separate environment if validation fails. Validate history, file hashes, signers, outstanding reservations and issued invoice totals before switching back. Reconcile post-snapshot activity under change control. Never drop the new history tables to roll back a live application.

## Repository handling

The seven tracked database, source and media archives are still present locally. Their index-only removals are staged. Hash comparison before and after untracking found no file changes. No commit or history rewrite was made. Before committing or deploying, inventory downstream copies and ensure independent protected storage. A pull that applies these deletions can remove previously tracked copies elsewhere. Restrict repository history access and conduct a separate exposure assessment.
