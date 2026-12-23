# Tally.ERP 9 | Accounting-only execution

**Current gate: offline only.** [Open the Gujarati demo](CMHP_ACCOUNTING_DEMO.html) in a browser. It requires no network or credentials. Select Purchase, add the entry, then Sales and Bank. Expand Day Book rows to inspect debits and credits. Refresh clears the demo. No Tally company is created by the page.

## 1. Manual practice, only after confirming a disposable company
Complete [setup](TALLY_ERP9_SETUP_GUIDE.md) first. Verify the installed current ERP 9 release and license on the QA machine. Available upgrade rows do not establish the running build or Silver status. Target 6.6.3 and separately record any discrepancy. No Prime or customer installation should be open. Confirm CMHP PHARMA TEST is the only loaded company and its empty directory was independently checked.

Use a disposable rehearsal snapshot. At Gateway choose Accounting Vouchers. Set the voucher date to 1 April 2026. Use F9 Purchase, switch to As Voucher if in invoice mode, and enter MANUAL-P18 as reference. Debit QA Purchase 1000, QA Input CGST 90 and QA Input SGST 90. Credit QA Supplier 1180. Confirm both sides before accepting. For F8 Sales use MANUAL-S18, debit QA Buyer 1180 and credit QA Sales 1000, QA Output CGST 90 and QA Output SGST 90. Inspect both in Day Book. Do not enter quantities or adjust stock. Keep this exercise separate from the clean automated run. Use the pristine sandbox snapshot for automation. Never delete existing accounting records or clear ERP claims.

For bank practice use only the offline demo. Receipt credits the buyer and debits bank. Payment debits the supplier and credits bank. Contra illustrates a cash withdrawal. Confirm how the accountant actually handles statement entries and transfers before implementing any bank import. Do not upload real statements.

## 2. ERP 9 XML review
Reviewed backend/apps/bmr/tally_sales.py, backend/tally_qa.py, backend/tally_qa_capture.py and tally_qa_fixtures/Invoke-QABill.ps1 against [ERP 9 XML request and response examples](https://help.tallysolutions.com/docs/td9rel54/integration-capabilities/case_study_1.htm) and [ERP 9 XML interface](https://help.tallysolutions.com/docs/td9rel54/integration-capabilities/using_XML_interface.htm).

|Check|Disposition|
|---|---|
|Export envelope, HEADER, TYPE Collection, ID, BODY/DESC/TDL|Structurally consistent with collection pattern. Only discovery omits SVCURRENTCOMPANY. Ledger and voucher exports require the exact dummy name.|
|Fields|Documentation demonstrates repeated NATIVEMETHOD tags. CMHP requests comma-separated methods including nested AllLedgerEntries fields. Verify the actual exported fields on ERP 9.|
|Creation|ERP 9 examples use Import, Data and Vouchers in header request/type/ID. CMHP uses Import Data with BODY/IMPORTDATA, REQUESTDESC/REPORTNAME and REQUESTDATA. Acceptance of this alternative envelope is unverified. Never send both formats as retries.|
|Accounting entries|Check Create, voucher type, YYYYMMDD, REFERENCE, party, ISINVOICE No, signed AMOUNT and ISDEEMEDPOSITIVE for each ALLLEDGERENTRIES.LIST. No inventory rows. Verify against an ERP 9 export of the manual example.|
|Read-back|Require one creation, zero errors, no contradictory counters, unique FY match, then exact day, party, type, reference, assigned number, ISCANCELLED No, signed party total and exact signed ledger rows. Unknown response, encoding, omitted fields or mismatched amounts require investigation. HTTP 200 alone proves nothing.|

## 3. Controlled run for a QA administrator
Only after the isolation gate, provision a separate local ERP checkout and empty local PostgreSQL database cmhp_tally_qa3 at 127.0.0.1 with a dedicated role. Use QA-only credentials, local debug settings, port 9000, no production fallback mappings and exactly one synthetic ERP company QA3. Use its authorized mapped administrator. Never enable DEBUG on the customer server. Verify mappings against masters.json and record finance review.

From the QA project root start the recorder. This step sends a discovery request. It must never be run against the default unverified installation.

~~~powershell
.\venv\Scripts\python.exe backend\tally_qa_capture.py --edition ERP9 --isolated-company "CMHP PHARMA TEST" --drop-round-reply
~~~

Use the QA ERP frontend pointed at 127.0.0.1:8013 to check the connection and save approved QA mappings. In another PowerShell 7 terminal run one case at a time. Use only the QA3 numeric ERP ID.

~~~powershell
$qaId = [int](Read-Host 'QA3 ERP ID')
.\tally_qa_fixtures\Invoke-QABill.ps1 -CompanyId $qaId -Case P18
~~~

Stop at preview until all lines agree with [expected results](TALLY_ERP9_EXPECTED_RESULTS.md). Confirm one reference only. Inspect the receipt and Day Book, then repeat individually for S18, IG, MIX, DISC and ROUND last. The script uses authenticated QA scanner endpoints. It does not authorize real business purchases. The education-mode examples are accounting splits only.

## 4. Recovery and evidence
- Preserve the private cmhp-qa3-evidence-ERP9 folder under the operator home, including .claim files. Record UTC, case, request, HTTP status, sanitized XML response, counters, trace ID, voucher number and review decision. No customer data.
- For ROUND the recorder intentionally drops the reply after reading it. Expect Check Tally. Stop. Check Day Book independently and use authorized read-only verification of the existing draft. Do not post again or change its reference. Keep all claims after restart. If missing, duplicated, cancelled or incomplete, escalate to finance.
- Check duplicate preflight without import. For wrong-company, missing master, malformed XML and cancellation use mocks. Do not load other companies. Check March 31 and April 1 using read-only date ranges. Never relax posting limits.
- Complete reconciliation before any other drill. Stop the QA server and disable QA operators when finished. No posting to customer books.
