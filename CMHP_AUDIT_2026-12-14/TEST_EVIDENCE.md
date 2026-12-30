# Test evidence and scope

The first run counted 1,050 distinct backend tests across 23 files. Of those, 1,042 passed, two failed and six errored. Six targeted reruns passed after a synthetic BAG fixture was added in temporary QA. This gives 1,048 distinct tests with passing evidence across runs. It is not a clean full-suite result.

|Backend file under backend/tests|Executed|First run|
|---|---:|---|
|test_p0_dispatch_qc.py|14|All passed|
|test_dispatch_invoice.py|8|All passed|
|test_batch_quality.py|19|2 failed due to missing trigger|
|test_page_access.py|6|All passed|
|test_stock_movements.py|45|All passed|
|test_material_issues.py|10|All passed|
|test_production_custody.py|4|All passed|
|test_bmr.py|16|All passed|
|test_batch_plans.py|49|All passed|
|test_batch_number_allocation.py|33|All passed|
|test_incoming_inspections.py|75|All passed|
|test_receiving.py|84|6 setup errors, all six passed on fixture rerun|
|test_purchase_orders.py|94|All passed|
|test_sales_order_confirmation.py|48|All passed|
|test_material_imports.py|34|All passed|
|test_auth.py|45|All passed|
|test_permissions.py|45|All passed|
|test_store_permissions.py|60|All passed|
|test_formula_approval.py|47|All passed|
|test_formula_imports.py|47|All passed|
|test_sales_orders.py|61|All passed|
|test_purchase_requests.py|125|All passed|
|test_material_requisitions.py|81|All passed|

## Reproduction conditions

Python 3.12.7, Django 5.2.17, DRF 3.16.1, PostgreSQL 18.1. Each temporary cluster used a random loopback port and isolated data directory, a generated credential, a separate media directory, local-memory email and fast test password hashing. The harness checked the server data directory before table creation. It created model tables with Django schema_editor and no migration executor writes. Permission fixtures used 92 active code/scope definitions, without copying any users or transactions. Synthetic users, orders and documents came from test builders. No production or development write tests ran.

Selected modules were loaded with unittest, using Django test environment setup and TestCase or SimpleTestCase. TransactionTestCase-only cases were excluded to avoid unrelated flush behavior. Additional probes used separate PostgreSQL connections and committed synthetic fixtures. Probe counts are separate from suite totals. All successful QA clusters were shut down and removed. An initial Windows pipe startup attempt was stopped before schema setup and excluded from counts.

The two failing assertions expected database errors on raw update and delete. The model-only schema does not include the trigger from quality migration 0008. Development catalog inspection returned trg_prevent_batchqualitydecision_modification enabled in origin mode. Its behavior was not exercised there. The receiving errors required BAG from receiving migration 0004. No default container was inserted into development.

## Client

Node 24.22.1, Vitest 3.2.7. Two isolated attempts under the system temporary directory failed during collection on /@vite/env. A clean temporary copy on the workspace drive using the original Vite configuration, thread pool and two workers passed 63 files and 328 tests in 168.51 seconds. Console diagnostics included jsdom navigation not implemented and AggregateError. No browser user journey, deployed API integration or render timing was established. The other client was absent. No coverage percentage was measured.

## Historical evidence

The 28 October log _audit_backend_tests.log recorded 2,220 tests, six failures and 67 errors. The log contains 56 NotSupportedError lines involving FK-dependent truncation, which need not represent 56 independent root causes. Other assertions include 2018 queries versus a limit of 30 and 403 versus 405. The fresh import suite measurements are in PERFORMANCE_AUDIT_REPORT.md. Different checkout, database setup and test selection prevent a direct regression comparison. No claim that all historical failures are resolved.

## Remaining assurance work

A migration-complete QA baseline, all transaction and remaining unit tests, coverage instrumentation, browser-to-API flows, independent restore drill, multi-tenant long-duration traffic and production configuration validation are outstanding. The release decision does not depend on assuming any of these pass.
