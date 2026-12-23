# Migration approval record · 15 December 2026

**Decision pending. No conversion or rollout approved.** The loopback development snapshot contains 13 active users, three existing global administrators, one recognized store manager and nine accounts that the former conversion would have assigned fallback. The previous anonymized matrix matches these totals. Zero active accounts carried the exact scoped SUPER_ADMIN code. The synthetic test explicitly creates one to cover that risk.

## Current and projected access

Aliases follow user primary-key order. C, S, D and R represent companies, stores, HR departments and distinct role code labels. The same label in two scopes does not imply identical grants. Empty parentheses mean an active membership without an active role. A dash means no association found. Text indicates whether the independent user department string is populated. A department string is not a permission. Zero and one mean false and true. “After” refers to the entire corresponding row of scope and privilege flags, with blank new role, page configuration false and no newly seeded page permissions. The old outcome column is a counterfactual, not a recommended grant.

|Account|Companies and roles|Stores and roles|Text|HR dept/company|Staff|Global|Scoped admin|Old outcome|After revised 0042|
|---|---|---|---|---|---|---|---|---|---|
|U1|C1(R1) C2(R2)|S1(R3)|-|D1/C1|1|1|0|ADMIN|retain U1|
|U2|C1()|-|-|-/-|1|1|0|ADMIN|retain U2|
|U3|C1()|-|-|-/-|1|1|0|ADMIN|retain U3|
|U4|C1(R4) C2(R4)|S1(R4)|-|D1/C1|0|0|0|Store manager|retain U4|
|U5|C1(R5,R6)|S1(R7)|-|D1/C1|0|0|0|Fallback|retain U5|
|U6|C2(R6)|-|-|D2/C2|0|0|0|Fallback|retain U6|
|U7|C1(R8)|-|yes|D1/C1|0|0|0|Fallback|retain U7|
|U8|C1() C2()|-|yes|-/-|0|0|0|Fallback|retain U8|
|U9|C1()|-|yes|-/-|0|0|0|Fallback|retain U9|
|U10|C1()|-|yes|-/-|0|0|0|Fallback|retain U10|
|U11|C1()|-|yes|-/-|0|0|0|Fallback|retain U11|
|U12|C1()|-|yes|-/-|0|0|0|Fallback|retain U12|
|U13|-|-|-|-/-|0|0|0|Fallback|retain U13|

No active memberships referenced inactive companies or stores. The checked HR profile department relationships had no inactive department or missing active membership for the department company. U8–U12 have text without a profile department. U13 has no active membership. HR and the access owner must validate these records and any intended cross-company rights. Review each of U1–U3 for continuing global need. A global flag has wider reach than a membership, including the BMR superuser fallback. No access was granted or withdrawn.

The pending permissions 0042 function preserves existing scoped role assignments. In permissions/services.py, configured users require a membership and derive access from assigned pages, while unconfigured users follow legacy permissions. A user without a role must not be assumed entitled to a dashboard or inventory access. Before enabling global per-user pages, review the rights those page codes would convey in every active company and store. Existing installations that already ran the older migration need a separately approved comparison against a trusted prior snapshot. Editing the pending file cannot reverse an earlier conversion.

## Nine pending steps

Read-only development inspection found 161 applied migration rows with no duplicate migration keys. The migrated synthetic graph contains 170 and has no pending steps. The additions below are dependencies for the current code. No change was applied to existing databases.

|Step|Impact, dependencies and release conditions|
|---|---|
|users 0005|After users 0004. Adds role and page configuration fields. Keep legacy users unconfigured.|
|permissions 0041|After permissions 0040 and user dependency. Creates UserPageAccess. Confirm per-user page uniqueness and absence of unintended grants.|
|permissions 0042|After permissions 0041, users 0005 and initial company and store tables. The pending version preserves memberships and does not elevate global privileges. Verify with test_page_access and signed account review.|
|hrms 0002|After hrms 0001. Creates shift assignments, HR settings, leave ledger, payroll adjustments and runs. Alters employee and attendance structures and company-specific uniqueness. No duplicate non-null company keys were observed on 3 attendance, 4 payroll and 14 holiday records. Review null company handling and HR ownership.|
|receiving 0007|Nullable expiry and retest fields. No backfill, no implied clearance.|
|stock_movements 0007|Receipt-to-issue splits and quarantine default. Deploy together with receiving changes. Historic movements require independent evidence.|
|bmr 0007|Shipment lines and unique company/order key. No duplicate keys in local history. Resolve X1 and approve one-shipment policy first.|
|bmr 0008|Adds version fields, cancellation and snapshots. Legacy versions cannot be inferred. Require compatible clients.|
|audit 0003|After document and movement structures. Eight append-only triggers. Restrict owner and maintenance privileges and test independent retention.|

## Required approvals

1. Customer access owner and IT security sign the individual company, store, department, page and administrator matrix. Explicitly document any grants needed by the nine fallback accounts. No automatic assignment.
2. QA, Finance and Stores sign the historical exception register and compatible workflow rules. HR validates attendance, holiday and payroll scope.
3. DBA and change owner approve a separately scheduled rehearsal with representative data, backup and media recovery, downtime, rollback criteria and write reconciliation. An upgrade of any existing database requires explicit authorization. Do not reverse populated version, movement or permission tables to roll back. Restore a validated matching snapshot to a separate environment and reconcile any intervening activity.

The synthetic restore proves the clean graph can start. It does not establish an in-place upgrade of the current business database. See RECOVERY.md for the earlier trigger reversal rehearsal.
