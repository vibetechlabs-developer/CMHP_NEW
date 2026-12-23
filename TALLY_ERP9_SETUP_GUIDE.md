# CMHP | Create the Tally.ERP 9 6.6.3 test company

**Preparation only. Stop before connecting until the empty test company is confirmed.** Use the exact company name **CMHP PHARMA TEST** throughout. A matching name in an existing dataset is insufficient. No company number from an existing installation is needed.

## 1. Choose a safe machine

1. Ask the ERP administrator for an isolated Windows test PC or VM with Tally.ERP 9 **6.6.3** and permission to use it. Check the release on the ERP 9 application information screen. Keep TallyPrime closed. Do not use an existing company, a customer backup or the customer's live installation.
2. Use a clean installation with no company auto-load, no customer data files, no shared data paths, no remote companies or custom production TDL. The previously detected installation automatically opens existing data. **Do not launch that installation to follow this guide.** If a real company appears, stop without querying or editing it.
3. On the isolated PC create a new empty local folder such as `C:\CMHP-QA\ERP9\Data`. Keep this folder separate from backups and any other accounting installation. Restrict the folder to the QA team. Block inbound network access to port 9000. Do not configure port forwarding or remote synchronization.

## 2. Create the dummy company

1. Open only the clean ERP 9 installation. Select **Create Company** on the startup screen. On a clean Gateway screen the alternate path is **Alt+F3 → Company Info → Create Company**. [ERP 9 company setup](https://help.tallysolutions.com/docs/te9rel66/Maintaining_Company_Data/Company_Info/setup-cmp-te9.htm)
2. Set **Directory** to the empty folder above. Check the path before saving. Type **CMHP PHARMA TEST** in both Name and Mailing Name. Use a fictional address and no customer phone number, email, GSTIN, PAN or bank details.
3. Select India, Gujarat and INR. For this dedicated accounting-only exercise, select Accounts Only where offered. Start the financial year and books on **1 April 2025** to allow a read-only March 2026 boundary check. The six transactions are all dated **1 April 2026**, in FY 2026–27. Do not change the PC clock.
4. Keep remote services and synchronization off. Accept with **Ctrl+A**. Record the assigned dummy company number, data directory and build in the restricted QA log. Never select an existing company by number alone.
5. At Gateway, use **Alt+F2** to set the period 1 April 2026 through 31 March 2027. Confirm only CMHP PHARMA TEST is loaded. Open **Display → Day Book** and confirm no accounting entries exist. Verify there are no opening balances in the Trial Balance.
6. Under **F11 → Statutory & Taxation**, enable GST only for this test company if needed to expose GST tax types. Have finance choose the sandbox registration settings. Never enter a real business identifier or invent one to get past validation. If a required field cannot be supplied safely, leave the GST tests blocked.
7. For this fixture, use accounting vouchers with automatic numbering for Sales and Purchase. Record numbering mode and any prefixes. Use no inventory or bill-wise allocations. Keep automatic ledger creation and voucher overwrite disabled where available. No tax filing, e-invoicing, print or email submission is part of this test.

## 3. Create all twelve ledgers

Use **Gateway of Tally → Accounts Info → Ledgers → Create**. For each row enter the name exactly, select the direct parent in **Under**, apply the indicated purpose, leave opening balance zero and save with **Ctrl+A**. Use GST as the duty/tax type for the six tax rows and choose the corresponding tax type. The names distinguish input and output. Verify the actual tax settings independently. Do not hard-code 18% on a shared ledger because the fixtures include mixed rates. [ERP 9 GST ledger instructions](https://help.tallysolutions.com/article/Tally.ERP9/Tax_India/gst/creating_gst_ledgers.htm)

|Role|Ledger name|Under|Use|
|---|---|---|---|
|customer|QA Buyer|Sundry Debtors|Synthetic sales party|
|supplier|QA Supplier|Sundry Creditors|Synthetic purchase party|
|sales|QA Sales|Sales Accounts|Net sales|
|purchase|QA Purchase|Purchase Accounts|Net purchase|
|cgst|QA Output CGST|Duties & Taxes|GST · Central Tax · output|
|sgst|QA Output SGST|Duties & Taxes|GST · State Tax · output|
|igst|QA Output IGST|Duties & Taxes|GST · Integrated Tax · output|
|input_cgst|QA Input CGST|Duties & Taxes|GST · Central Tax · input|
|input_sgst|QA Input SGST|Duties & Taxes|GST · State Tax · input|
|input_igst|QA Input IGST|Duties & Taxes|GST · Integrated Tax · input|
|discount|QA Discount|Indirect Expenses|Control ledger, zero movement expected|
|rounding|QA Round Off|Indirect Expenses|Signed rounding difference|

Compare with [masters.json](tally_qa_fixtures/masters.json). Count twelve additional ledgers, excluding ERP 9 built-ins. Never create a second ledger to work around a mismatch. No automatic master import is included. QA Buyer is a synthetic accounting counterparty. The IGST case validates a ledger split only, not place of supply or statutory eligibility.

## 4. Prepare the private endpoint and confirm isolation

1. On the isolated installation use **Gateway → F12 Configure → Advanced Configuration**. Configure ERP 9 for server operation on 9000. Use the minimum required services. The connector uses HTTP XML. ODBC alone does not demonstrate XML readiness. [ERP 9 server configuration](https://help.tallysolutions.com/docs/te9rel64/sync/configuring_client_server.htm)
2. Check the listener locally with `Get-NetTCPConnection -LocalPort 9000 -State Listen`. Use the reported process ID with `Get-Process -Id <PID>` and verify the executable belongs to ERP 9 6.6.3. Require an isolated network and firewall blocking external access even when a listener binds all interfaces. Never expose port 9000 publicly.
3. Save a clean sandbox snapshot with the masters and no vouchers. Record the edition, build, directory, company name and number, period, empty Day Book, ledger list, operator and reviewer. Have the reviewer confirm there is **no customer data accessible**. Keep screenshots private.
4. Only after confirmation proceed to [execution](TALLY_ERP9_TEST_EXECUTION.md). Finance must review ledger identities and classification before accepting results. If anything is uncertain, stop here. Customer posting stays disabled.
