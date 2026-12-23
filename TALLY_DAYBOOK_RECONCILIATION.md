# Phase 3 | Day Book reconciliation

**Actual Tally.ERP 9 and Prime comparisons BLOCKED. Finance approval outstanding.** No Day Book was opened or exported. No observed voucher numbers or opening/closing balances. Supplied XML samples have no independent matching ERP population. Do not use them as proof.

## Acceptance worksheet — synthetic INR, 1 April 2026

All references start CMHP-QA3-. Party is QA Buyer except P18, which uses QA Supplier. All amounts below are expected. Actual values and variances remain unknown.

|Ref|Type|Taxable|CGST|SGST|IGST|Discount|Round|Net|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|S18|Sales|1000|90|90|0|0|0|1180|
|P18|Purchase|1000|90|90|0|0|0|1180|
|IG|Sales|1000|0|0|180|0|0|1180|
|MIX|Sales|1000|42.50|42.50|0|0|0|1085|
|DISC|Sales|900|81|81|0|100|0|1062|
|ROUND|Sales|101|9.09|9.09|0|0|−0.18|119|
|5 sales|Period|4001|222.59|222.59|180|100|−0.18|4626|
|1 purchase|Period|1000|90|90|0|0|0|1180|

MIX uses ₹500 at 5% and ₹500 at 12%. DISC uses ₹1,000 less 10% before tax. The bridge credits net sales, with no separate discount line. An accounting-only Day Book cannot independently prove the discount or mixed-rate breakdown. Require the original independently reviewed invoice and line worksheet. If evidence is absent leave the check blocked. Never fill missing values from expected.json.

### Expected signed net movement
Debits negative, credits positive. QA Buyer −4626, QA Sales +4001, QA Output CGST +222.59, QA Output SGST +222.59, QA Output IGST +180, QA Round Off −0.18, QA Supplier +1180, QA Purchase −1000, QA Input CGST −90, QA Input SGST −90. No movement expected for QA Discount or QA Input IGST. Net zero. See [all signed rows](tally_qa_fixtures/expected.json).

### What was executed
The mocked API test checked every outbound signed row, returned synthetic voucher numbers, reconciled one dropped reply using read-only verification and compared six mock rows using backend/tally_reconcile.py. The mock book derives from the acceptance fixture and does not constitute independent accounting evidence. A second negative comparison replaced S18 tax 90/90 with 89/91 while holding ₹1180 fixed. The utility returned two period differences, two document signatures and two ledger movements. Missing, duplicate, cancelled and wrong-number cases were detected.

## Independent procedure
1. Before any cancellation drill, a second person opens the isolated edition's Day Book for the full test period and exports every voucher, including any unexpected records. Record edition/build, company identifier, date range, time, numbering mode and independent reviewer. Save originals outside the repository in restricted QA storage.
2. Normalize only the six-case run to daybook.json in a new restricted folder. Use the schema of expected.json with additional fields voucher (actual number as text) and cancelled (explicit boolean). Preserve exact names, type, dates, references and signed ledger arrays. Reject unknown tax splits, unsupported records and unexplained balances. Never drop additional rows to force equality. Put negative drills in a separate period or disposable copy.
3. Independently transcribe ERP verified results into receipts.json as an object mapping each reference to the exact assigned number as text. Never derive these from Day Book. Compare each ERP preview and saved scan to the worksheet. Stop on any discrepancy.
4. From the project root, set $run to the folder path and run the following PowerShell commands. Both processes must exit zero. The wrapper adds voucher number and cancellation checks to the existing comparison.

~~~powershell
.\venv\Scripts\python.exe backend\tally_qa.py compare $run
if ($LASTEXITCODE) { throw 'Review QA receipts and Day Book' }
.\venv\Scripts\python.exe backend\tally_reconcile.py tally_qa_fixtures\expected.json (Join-Path $run 'daybook.json')
if ($LASTEXITCODE) { throw 'Financial differences found' }
~~~

5. Verify opening balance plus signed movement equals closing balance for each ledger. Independently investigate any difference or unsupported proof, retain claims, and sign the edition-specific comparison with finance. No automated correction or customer posting.
