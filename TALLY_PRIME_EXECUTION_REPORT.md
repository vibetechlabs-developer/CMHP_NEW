# Phase 3 execution report | 16 December 2026

**NOT READY for customer posting.** Customer product reported as Tally.ERP 9. Exact customer release unknown. TallyPrime should remain a separate optional compatibility track. Neither edition was opened. No calls to a real Tally HTTP service, no vouchers or ledgers created in accounting software, no production changes and no cloud agent deployment.

## Environment evidence
Local Windows installation records and executable paths showed Tally.ERP 9 Series A 6.6.3 Build 13763 and TallyPrime Series A 7.2.0 Build 29802. This is local evidence only. It does not establish an active license or a customer version. No running tally.exe or listening TCP 9000 process found on the host. ERP 9 configuration specified Both, port 9000. Prime specified None, port 9000. Both have default company auto-load enabled. No confirmation that those datasets are disposable. Neither was loaded or queried. The absence of a verified isolated test company is a hard stop.

CMHP uses loopback HTTP XML with 8-second socket timeout and 4 MB response cap. The bridge checks one mapped company, ledger groups and applicable identity fields, searches the FY, examines import counters, then verifies a unique FY and dated voucher, party, assigned number, non-cancellation, signed amount and all ledger entries. This behavior is from code inspection and mocks. No Prime or ERP 9 acceptance is implied.

## Actual scenario register
The original 12 case IDs are preserved. Case 01 includes connection and selection. Case 10 covers the independent Day Book. **For every row**, real request XML, HTTP status, response XML, import result, assigned number and read-back result are unavailable because no requests were transmitted. References below are planned only. No response is represented as HTTP 200.

|Case|Scenario|Planned reference or scope|ERP 9|Prime|
|---|---|---|---|---|
|01|Connection and company selection|CMHP PHARMA TEST|BLOCKED|BLOCKED|
|02|Ledger collection and identity|12 synthetic masters|BLOCKED|BLOCKED|
|03|Sales creation|CMHP-QA3-S18|BLOCKED|BLOCKED|
|04|Purchase creation|CMHP-QA3-P18|BLOCKED|BLOCKED|
|05|Nested ledger entries|All six|BLOCKED|BLOCKED|
|06|Voucher numbering|All six|BLOCKED|BLOCKED|
|07|GST, discount and round-off|S18, P18, IG, MIX, DISC, ROUND|BLOCKED|BLOCKED|
|08|Cancellation indicators|Separate disposable copy|BLOCKED|BLOCKED|
|09|Verified voucher read-back|All six|BLOCKED|BLOCKED|
|10|Independent Day Book|1 April 2026 run|BLOCKED|BLOCKED|
|11|Financial-year boundary|31 March / 1 April|BLOCKED|BLOCKED|
|12|Lost response, timeout and recovery|CMHP-QA3-ROUND|BLOCKED|BLOCKED|

Actual result per edition is 0 PASS, 0 FAIL, 12 BLOCKED. Finance-approved results 0. Customer pilot, real rejection behavior, installed release-specific XML fields, live GUID validation, network exposure testing and cloud agent deployment are NOT TESTED.

## Automated execution — isolated PostgreSQL 18, mocked Tally
**53 PASS, 0 FAIL.** Django modules tests.test_tally_sales, tests.test_invoice_scanner, tests.test_tally_audit, tests.test_tally_phase2 and tests.test_tally_qa. Seven new tests included. The disposable database was destroyed and local temporary cluster stopped. The earlier 107-test run is historical and is not added to these counts. Frontend and full ERP suites were not rerun in Phase 3.

- PASS — Six known-value API drafts, signed previews, exact outbound XML guards, simulated creation counters, FY and day reads, assigned numbers and signed ledger comparisons. The mock reads from synthetic expected rows. It cannot prove Tally's actual XML conventions.
- PASS — Simulated lost reply after recording ROUND, Check Tally state, refusal to repost, read-only verification of the original. One mock import per reference. Separate recorder restart guard and concurrent worker tests passed.
- PASS — Mock refusal, timeout, invalid XML, wrong company, missing or wrong ledger, contradictory/rejected counters, duplicate detection, cancelled or incomplete read-back and date boundaries. No real rejection message observed.
- PASS — Offline comparison detected a balanced but misallocated tax split and missing, duplicate, cancelled and wrong-number records. See [reconciliation worksheet](TALLY_DAYBOOK_RECONCILIATION.md).
- NOT TESTED — Full Windows operator login, interactive confirmation, QA server against a running Tally installation and actual Day Book extraction. PowerShell helper parsed with zero syntax errors. No real response artifacts produced.

## Deliverables and next gate
[Runbook](TALLY_PRIME_TEST_PLAN.md), [dummy masters](tally_qa_fixtures/masters.json), [draft inputs](tally_qa_fixtures/drafts.json), [expected entries](tally_qa_fixtures/expected.json), [operator script](tally_qa_fixtures/Invoke-QABill.ps1), [capture launcher](backend/tally_qa_capture.py), [comparison wrapper](backend/tally_qa.py), [tests](backend/tests/test_tally_qa.py) and [agent implementation plan](TALLY_CLOUD_AGENT_IMPLEMENTATION_PLAN.md). No migration or production bridge edit.

Use a fresh offline ERP 9 sandbox matching the customer's release first. A mapped educational administrator can exercise connector-level purchases, IGST and discounts only in this sandbox. The production purchase block and unsupported tax restrictions remain. Require independent finance approval of source authorization, tax classification and mappings, actual signed voucher read-back, Day Book and closing balance agreement, recovery drills and secure deployment before a customer pilot.
