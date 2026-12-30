# Final test evidence · 15 December 2026

## Scope and revisions

The inspected master commit was 505f560bff4361c6c331807d3cd923d3bb5f640b. Git reported seven staged archive removals, 60 unstaged modifications, 229 unstaged legacy frontend deletions and 16 untracked status entries with directories summarized. All 73 baseline non-archive file hashes matched CHANGES.csv before changes. The original 14 December full run preceded the last protected invoice snapshot change. This cycle re-ran the full suite with that snapshot and then added a scoped return safeguard and three tests.

|Current delta relative to the 14 December manifest|SHA-256|
|---|---|
|backend/apps/stock_movements/services.py|61b5f19bb485d5a36af695b276ded6c63ebac7811ad862a669c1d265481524a9|
|backend/tests/test_return_release.py|6db3fd529448ed26572ffc0f6d46948751700f0bc6b67a99e3a47b732151200b|

The frontend input hash was 592130e219ed26dc876efd61c39074f42d982c52bf33fb65a2f5ac7954014d62 and its disposable Vite build hash was c1d730185888ea521fd3928f794791f7fa7c729323d26d900b05c7d68047bb65. These matched the previous report. The test wrapper copies the selected frontend, excluding its .env and previous build. These hashes do not attest an installed deployment.

## Commands

Run from the reviewed workspace with the installed QA dependencies. Each backend runner invocation provisions an isolated temporary loopback PostgreSQL 18 cluster with ephemeral credentials and verifies its data directory before migrating. It replaces the application database configuration before Django startup, isolates media, uses local email and fast password hashing for testing and shuts down the temporary cluster. No load was sent to an existing database.

```powershell
venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py tests
venv/Scripts/python.exe -B -u backend/scripts/qa_frontend.py
venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py browser
venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py restore
venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py search
venv/Scripts/python.exe -B backend/scripts/qa_transport.py
git diff --check -- backend frontend-junior
```

## Results and interpretation

* Initial Django rerun returned FINAL 2347 0 0 0. After the return guard and three new tests, 2,350 passed with zero errors, failures or skips. Final columns are tests, failures, errors and skips. Counts overlap across runs.
* Both frontend runs passed all 329 tests across 64 files and Vite returned exit 0. The last run took 102.80 seconds for Vitest.
* The offline transport script passed redirect, secure-cookie configuration, header and origin assertions and eight unsafe override checks. Actual TLS termination and file-serving rules remain outside this run.
* Browser mode exercised real authentication, HTTP and the React dispatch component in a temporary Chrome profile. The expected 404 was cross-company denial. A favicon 404 is incidental. The 409 responses were stale material and BMR versions, and 400 responses challenged missing or non-independent approvals. The other workflows use browser HTTP requests. This is not full UI acceptance.
* A synthetic stock poster with purchase_orders.view, stock_issue.view, stock_issue.post and receiving.view but without incoming_qc.decide reproduced a 200 RELEASED_USABLE with blank decision reason before the guard. Afterward the same probe returned 403. The owner must formally approve the combined store and QC model. No role conversion took place.
* The synthetic backup was 724,291 bytes. The restored database passed startup checks and both original races, followed by the return race. No media backup, recovery-time objective or in-place customer upgrade was tested.
* The separate release trace linked supplier, receipt, issued quantity 5, production custody, a batch of 50, shipment, customer and invoice of 1,060. An outer rollback isolated the post-shipment rejection probe from the restore fixture. The restored test order used 10 units and invoice total 106. The historical read-only account and inventory evidence are in FINAL_PERMISSION_REVIEW.md and HISTORICAL_DATA_RECONCILIATION.md.
* There is no line or branch coverage percentage. The previous report and its original files are retained. QA outcomes are engineering evidence only.

## Selected final console evidence

### Backend
```text
System check identified no issues (0 silenced).
discovered 2350
progress 100 0 0
progress 200 0 0
progress 300 0 0
progress 400 0 0
progress 500 0 0
progress 600 0 0

[Task 14B perf] 100 formulas x 5 lines (500 rows) - preview: 20 total queries, 0.122s; commit: 32 total queries, 0.221s (actual totals, not the 4-query lookup-only claim; measured in this test run's own environment, not a general performance claim).
progress 700 0 0
progress 800 0 0

[Task 14C perf] 2000-row preview: 10 queries, 0.295s; commit: 18 queries, 0.574s (measured in this test run's own environment, not a general claim).
progress 900 0 0
progress 1000 0 0
progress 1100 0 0

[Task 14A perf] 2000-row preview: 14 queries, 0.330s; commit: 21 queries, 0.363s (measured in this test run's own environment, not a general claim).
progress 1200 0 0
progress 1300 0 0
progress 1400 0 0
progress 1500 0 0
progress 1600 0 0
progress 1700 0 0
progress 1800 0 0
progress 1900 0 0
progress 2000 0 0
progress 2100 0 0
progress 2200 0 0
progress 2300 0 0
FINAL 2350 0 0 0
```
### Browser
```text
GET /api/v1/auth/csrf/ 200
POST /api/v1/auth/login/ 200
GET /favicon.ico 404
POST /api/v1/stores/1/material-issues/1/post/ 200
POST /api/v1/stores/1/material-issues/1/post/ 409
POST /api/v1/stores/1/material-issues/1/post/ 200
POST /api/v1/auth/login/ 200
GET /api/v1/companies/2/batch-quality/ 404
POST /api/v1/companies/1/batch-quality/ 201
POST /api/v1/companies/1/batch-quality/2/qa-release/ 400
POST /api/v1/companies/1/batch-quality/2/qc-decisions/ 200
POST /api/v1/companies/1/batch-quality/2/qa-release/ 400
POST /api/v1/auth/login/ 200
POST /api/v1/companies/1/batch-quality/2/qa-release/ 200
POST /api/v1/auth/login/ 200
POST /api/v1/companies/3/bmr-documents/ 200
POST /api/v1/companies/3/bmr-documents/ 200
POST /api/v1/companies/3/bmr-documents/ 409
GET /api/v1/companies/3/revisions/bmr/2/ 200
GET /api/v1/companies/3/dispatch/tracking/ 200
GET /api/dispatch/tracking/ 200
GET /api/v1/me/page-access/ 200
POST /api/v1/companies/3/orders/2/dispatch-confirm/ 200
GET /api/dispatch/records/ 200
POST /api/v1/companies/3/orders/2/dispatch-confirm/ 200
GET /api/dispatch/tracking/ 200
GET /api/v1/companies/3/dispatch/tracking/ 200
Chrome 0 b'PASS 200,200,409,200,200,404,201,400,200,400,200,200,200,200,200,409,200,200,200,200'
```
### Restore, concurrency and negative challenges
```text
migration count 170 pending 0
trace customers 1 shipped 50.000 remaining 0.000 invoice 1060
retest rejected, release blocked, prior shipments 1
trace rollback clean
restore 724291 (170,)
System check identified no issues (0 silenced).
coa APPROVED BMR 1
dispatch Counter({200: 10}) [341.2, [336.2, 405.4, 405.4], 10.59]
immutable invoice 1 106
dispatch count 1 1 ['B12']
shipment [Decimal('10.000')]
issues Counter({'ValidationError': 1, MaterialIssue.Status.POSTED: 1}) [226.5, [187.4, 265.6, 265.6], 5.13]
lot splits [Decimal('40.000')]
no supplier lot blocked 1
under test blocked 1
return guard 403
return guard 403
return guard 400
return race Counter({'RELEASED_USABLE': 1, 'ValidationError': 1}) [386.4, [318.2, 454.5, 454.5], 3.03]
return event count 1, free quantity 21.000
```

## Supplemental QA probes

The base commands reproduce the standard suites. The additional statements below ran in memory in the existing synthetic runner. To reproduce in a disposable copy of the runner, indent the first block inside the restore branch before seeding the dispatch fixture and the second after its withdrawal race. Do not run these against an existing database. The baseline unsafe response came from the same stock-poster setup before the guard.

```python
from tests.test_release_trace import ReleaseTraceTests
from apps.stock_movements.models import IssueLotAllocation,MaterialIssueMovement,LotQualityStatus
from apps.bmr.models import DispatchLine,DocumentRevision
from apps.quality.models import BatchQualityDecision
from apps.quality.batch_quality_services import record_qc_decision,require_release
from django.core.exceptions import ValidationError
from django.db.migrations.executor import MigrationExecutor
executor=MigrationExecutor(connection)
assert not executor.migration_plan(executor.loader.graph.leaf_nodes())
print("migration count",len(executor.loader.applied_migrations),"pending 0")
with transaction.atomic():
    ReleaseTraceTests().test_receipt_to_customer()
    split=IssueLotAllocation.objects.get()
    plan=split.issue.source_material_issue.batch_plan
    shipments=DispatchLine.objects.filter(allocation__stock__batch_plan=plan)
    assert shipments.count()==1
    shipped=shipments.get()
    stock=shipped.allocation.stock
    customers=set(shipments.values_list("allocation__sales_order_line__sales_order__customer_id",flat=True))
    assert len(customers)==1 and stock.quantity==shipped.quantity==50
    case=stock.quality_case
    from apps.quality.models import BatchQualityCase
    signer=case.decisions.get(decision_type="BATCH_QC").decided_by
    print("trace customers",len(customers),"shipped",shipped.quantity,"remaining",stock.quantity-shipped.quantity,"invoice",DocumentRevision.objects.get(kind="invoice").payload["data"]["total"])
    case,_=record_qc_decision(user=signer,quality_case_id=case.pk,expected_version=case.version,outcome="REJECTED",remarks="Synthetic post-shipment challenge")
    try: require_release(case,packaged=True)
    except ValidationError: print("retest rejected, release blocked, prior shipments",shipments.count())
    else: raise AssertionError("stale release")
    assert shipments.count()==1
    transaction.set_rollback(True)
assert not DispatchLine.objects.exists()
print("trace rollback clean")
```

```python
from apps.receiving.models import GoodsReceiptLine
from apps.stock_movements.models import LotQualityStatus, MaterialIssueMovement
from django.core.exceptions import ValidationError
for field in ("no supplier lot","under test"):
    with transaction.atomic():
        if field=="no supplier lot":
            GoodsReceiptLine.objects.filter(pk=IssueLotAllocation.objects.get().receipt.source_receipt_line_id).update(lot_reference="")
        else:
            LotQualityStatus.objects.filter(stock_movement=IssueLotAllocation.objects.get().receipt).update(status="UNDER_TEST")
        request=i._create_issue("1").json()
        try: post_material_issue(actor=i.user,material_issue_id=request["id"],expected_version=request["version"])
        except ValidationError: print(field,"blocked",MaterialIssueMovement.objects.count())
        else: raise AssertionError("unsafe posting")
        assert MaterialIssueMovement.objects.count()==1
        transaction.set_rollback(True)
from apps.stock_movements.services import record_unused_or_defective_return,decide_material_return_disposition,_eligible_lots
from apps.stock_movements.models import ProductionCustody,MaterialReturn
from apps.audit.models import AuditLog
from tests import test_material_issues as issues
from rest_framework.test import APIClient
custody=ProductionCustody.objects.get()
record_unused_or_defective_return(actor=i.user,custody_id=custody.pk,quantity=1,return_type="UNUSED",reason="Closed")
ret=MaterialReturn.objects.get()
reviewer=issues.make_user("return_reviewer")
issues.grant_company_permission(i.superuser,reviewer,i.company,"purchase_orders.view")
issues.grant_store_permission(i.superuser,reviewer,i.store,"stock_issue.view","stock_issue.post","receiving.view")
tester=APIClient()
url=f"/api/v1/stores/{i.store.pk}/material-returns/{ret.pk}/disposition/"
for actor,reason,expected in [(reviewer,"",403),(reviewer,"Review",403),(i.user,"",400)]:
    tester.force_authenticate(actor)
    result=tester.post(url,{"disposition":"RELEASED_USABLE","reason":reason},format="json")
    print("return guard",result.status_code)
    assert result.status_code==expected
ret.refresh_from_db()
assert ret.disposition=="HELD_UNASSESSED"
def return_decision(j):
    return decide_material_return_disposition(actor=i.user,return_id=ret.pk,disposition="RELEASED_USABLE",reason="Trace R1").disposition
counts,*stats=race(2,return_decision)
print("return race",counts,stats)
assert counts=={"RELEASED_USABLE":1,"ValidationError":1}
assert AuditLog.objects.filter(action="material_return.disposition_decided",target_id=ret.pk).count()==1
free=sum(x for lot,x in _eligible_lots(dict(store_id=i.store.pk,material_id=i.material.pk,source_company_id=i.company.pk)))
print("return event count 1, free quantity",free)
assert free==21
```
