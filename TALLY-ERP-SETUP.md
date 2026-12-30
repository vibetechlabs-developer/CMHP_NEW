# CMHP invoicing to Tally.ERP 9

## Gujarati quick start

ERP → Invoicing → Tally → Check connection. Django જે કમ્પ્યુટર પર ચાલે છે એ જ કમ્પ્યુટર પર Tally port 9000 ચાલુ રાખો. Local DEBUG modeમાં mapping વગર ફક્ત CMHP PHARMA TESTના connectionની ચકાસણી થાય છે. આ સ્થિતિમાં ERP invoice પોસ્ટ થતી નથી. SmartBill ચાલુ રાખવાની જરૂર નથી.

Mapping પછી અધિકૃત operator માટે completed invoices દેખાશે. Dispatch confirm થયા પછી જ તેની સાચવેલી invoiceની નકલ વાપરી શકાશે. Check ledgers & preview દબાવી customer, company, debit, credit અને reference સરખાવો. Confirm & post દબાવવાથી Tallyમાં actual Sales voucher બનશે. Day Book ચકાસો. અસ્પષ્ટ result મળે તો ફરી entry ન કરો.

## Administrator setup

This integration runs inside Django without SmartBill. Migration bmr.0009 adds one settings table. Keep port 9000 private. Invoicing → Tally → Tally Settings is available to active superusers. Open only the intended Tally company. Select that company and its ledgers. Leave operators unchecked and choose Save read-only mapping. Only after accountant approval, select active members with invoice edit rights and confirm posting access. Use Disable posting even when Tally is offline. Changes are audited. Purchase and IGST fields store mappings for future use only.

Saved settings override server environment defaults. Example fallback for a synthetic QA environment using a fictitious company code and no enabled operators:

~~~dotenv
CMHP_TALLY_SALES='{"QA_EXAMPLE":{"company":"CMHP PHARMA TEST","operators":[],"sales":"Sales Account","cgst":"Output CGST","sgst":"Output SGST","rounding":"Round Off","packing":"Packing"}}'
~~~

Replace QA_EXAMPLE with the approved ERP Company.code. The operators list accepts numeric ERP user IDs, never usernames. Keep it empty for read-only connection checks. Restart Django after changing configuration. Invoice edit access and active company access also apply. The Tally party ledger must match the order customer exactly and sit directly under Sundry Debtors. Sales and tax ledgers require Sales Accounts and Duties & Taxes respectively. The buyer and consignee must agree. Use a single loaded Tally company.

The dispatch bridge supports Sales accounting vouchers. Inventory, batch, stock movement, bill allocations and statutory GST reporting are outside this bridge. CGST/SGST amounts are ledger splits only. Check Tally company tax configuration, rounding and receivables with the accountant on an isolated QA company before deployment. The dispatch bridge excludes IGST, separate freight, discounts and cess. No public endpoint for remote Tally.

## Scan Bill

Migration bmr.0010 creates ScannedBill. Invoicing → Scan Bill → Camera or Upload bill. Upload one printed invoice at a time. On desktop Camera may open the operating system file chooser. Verify values against the original, choose the exact party ledger, then review the debit and credit preview before Push to Tally. Review the result in Scan history and Tally Day Book. Files and raw OCR text are transient. Drafts retain the reviewed invoice fields. The history shows the latest 100 records. A Posting or Check Tally status requires manual reconciliation. Never create a second reference to retry.

Local DEBUG test mode allows a mapped superuser operator to post test purchases and sales only into CMHP PHARMA TEST without an ERP shipment. Elsewhere sales must match the issued dispatch snapshot. Purchase posting outside this test mode also requires CMHP_TALLY_PURCHASE_USERS containing a JSON object keyed by company code with explicitly authorised numeric operator IDs. Default is empty. Purchase needs Purchase Accounts, a Sundry Creditors party and separate input tax mappings when taxed. The scan editor uses pre-tax rates, percentage discounts, a single tax split, per-line rounding and at most ₹1 round-off. Verify any document the OCR cannot parse accurately. No statutory tax filing or stock receipt is performed.

The server accepts a document ID and signs the preview for three minutes. A dispatch-linked completed DocumentRevision supplies the values. Check Tally using the ERP invoice reference within the April–March fiscal year. A committed tally.claimed AuditLog entry blocks subsequent attempts, even after timeout. A successful response and matching read-back append tally.posted. For uncertain results reconcile the audit record and Tally Day Book manually. Do not delete the claim or replay the import. Separate manual or external postings are outside the ERP lock.

No production posting has been verified. Validate the ledger groups and sample XML with a real accountant-approved test voucher before enabling any client operator.
