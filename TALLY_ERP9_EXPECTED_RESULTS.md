# Tally.ERP 9 | Expected results for CMHP PHARMA TEST

**Planned values only.** Actual ERP 9 vouchers, numbers, Day Book and finance sign-off are unavailable. All six dummy transactions use 1 April 2026, INR and reference prefix CMHP-QA3-. [Draft fixtures](tally_qa_fixtures/drafts.json) · [Signed entries](tally_qa_fixtures/expected.json) · [12 ledgers](tally_qa_fixtures/masters.json)

|Case|Type|Taxable|CGST|SGST|IGST|Discount|Round|Net|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|P18|Purchase|1000|90|90|0|0|0|1180|
|S18|Sales|1000|90|90|0|0|0|1180|
|IG|Sales|1000|0|0|180|0|0|1180|
|MIX|Sales|1000|42.50|42.50|0|0|0|1085|
|DISC|Sales|900|81|81|0|100|0|1062|
|ROUND|Sales|101|9.09|9.09|0|0|−0.18|119|
|Five sales|Total|4001|222.59|222.59|180|100|−0.18|4626|

P18 credits QA Supplier and debits purchase and input tax. Sales debit QA Buyer and credit net sales and output tax. ROUND additionally debits QA Round Off 0.18. MIX combines 500 at 5% and 500 at 12%. DISC deducts 100 before tax from 1000. No posting to QA Discount or QA Input IGST. No stock or bank movement in this six-case run.

## Independent Day Book check
1. A second reviewer opens Gateway → Display → Day Book for 1 April 2026 in CMHP PHARMA TEST only. Check the full period for unexpected entries. Expect exactly five Sales and one Purchase. Check each assigned number against ERP verification, without assuming numbers are consecutive.
2. Open each voucher. Match reference, type, date, party, cancellation flag, amount and every signed ledger line. In XML debits are negative and credits positive. Check the original invoice worksheet for discounts and mixed rates because ledger totals alone cannot establish them.
3. Record independently observed rows in daybook.json with the signed entry format plus voucher as text and cancelled as a boolean. Record receipts.json from verified ERP numbers keyed by reference. Never copy expected values to manufacture a match. Follow the [reconciliation worksheet](TALLY_DAYBOOK_RECONCILIATION.md) to check ledger movements, opening and closing balances.
4. Compare both files in a restricted QA folder from the project root.

~~~powershell
$run = Read-Host 'Restricted folder holding receipts.json and daybook.json'
.\venv\Scripts\python.exe backend\tally_qa.py compare $run
if ($LASTEXITCODE) { throw 'Review mismatch. Never repost automatically.' }
~~~

A missing or extra reference, wrong number, swapped tax, cancellation, unknown allocation or incomplete evidence blocks approval. A second ROUND entry is a failure even if all balances appear correct. Preserve evidence, require finance review and leave customer posting disabled.

## Separate bank illustration
The offline demo adds QA Bank and QA Cash in memory only. Receipt 1180 from QA Buyer and Payment 1180 to QA Supplier offset their respective S18 and P18 balances. The independent Contra example withdraws 500. With zero opening bank balance the three examples together produce a credit bank balance of 500. They illustrate entry direction only and are excluded from the six-voucher acceptance totals.

## Offline evidence | 16 December 2026
54 Django tests passed, zero failures across test_tally_sales, test_invoice_scanner, test_tally_audit, test_tally_phase2 and test_tally_qa on isolated PostgreSQL 18 with mocked Tally. The Gujarati page was exercised in jsdom across nine examples, repeated clicks and reset. Actual ERP 9 imports and read-backs executed: zero. Not approved for customer use.
