# Live Tally and invoice management

## Operation

Run Django on the Windows server where Tally ERP 9 listens on the loopback interface. The bridge sends XML to 127.0.0.1:9000. Keep port 9000 private in the firewall. Browsers communicate with Django only.

Open **CMHP PRIVATE LIMITED** in Tally. The live workspace verifies the exact configured company before exporting data. The company connection timestamp comes from the successful audit event. Sales and Purchase reports read actual vouchers, including voucher types derived from those Tally types. A dash means the available ledger evidence could not establish the amount. Narrow the date range if Tally rejects an oversized export.

In Tally Settings, an ERP administrator selects the live company and each accounting ledger. The server checks the ledger group and GST head and saves the returned GUID when available. Input and output GST roles must be selected explicitly. No ledger is created. Configure the authorized operators and confirm posting access. The existing finance approval policy and dispatch evidence remain mandatory for ERP sales posting.

Invoice History supports editing and cancelling eligible unposted invoices. Deletion retains the cancelled record and its revision. A reason and confirmation are required. Dispatched invoices and invoices with posting claims remain locked. A reconciliation request preserves the record. An independent administrator can verify an uncertain ERP sales claim against the live Day Book using the original date, party, reference, amount and ledger allocations. Missing or mismatched evidence leaves the claim locked for manual finance review. The verification operation never creates a voucher.

## Windows deployment

1. Arrange a verified database backup using the existing server backup process. Preserve existing backups and Tally data. Deploy the reviewed commit during a maintenance window.
2. Confirm the server environment has the existing PostgreSQL settings and Django secrets. Set `CMHP_TALLY_COMPANY_NAMES` to a JSON mapping containing `{"CMHP":"CMHP PRIVATE LIMITED"}` for the CMHP company code. Preserve mappings for other companies. Preserve the finance-approved `CMHP_TALLY_FINANCE` configuration. ERP sales posting remains blocked without valid finance evidence.
3. From the repository root, use the server's existing Python environment:

   ```powershell
   .\venv\Scripts\python.exe backend\manage.py migrate --plan
   .\venv\Scripts\python.exe backend\manage.py migrate
   .\venv\Scripts\python.exe backend\manage.py check
   ```

   Audit migration 0004 adds context fields. Existing events retain an unknown outcome and blank context where unavailable. BMR migration 0011 adds the ledger GUID mapping field. Neither migration deletes business records.
4. Build and deploy the frontend using the existing deployment process:

   ```powershell
   Set-Location frontend-junior
   npm ci
   npm run build
   Set-Location ..
   ```

5. Restart the existing Django service. Run the read-only probe for a date with known vouchers:

   ```powershell
   .\venv\Scripts\python.exe backend\manage.py verify_live_tally --company "CMHP PRIVATE LIMITED" --date 2026-04-01
   ```

6. Refresh Company Connection, compare Sales and Purchase totals and voucher details against Tally Day Book, and map ledgers in Tally Settings. Verify company access and audit history with appropriate ERP accounts. Run the PostgreSQL test suite against an isolated test database. Do not post a financial voucher as a deployment smoke test.

## Verification and limitations

The development environment could not reach Tally or PostgreSQL. Live XML compatibility, database trigger enforcement and the complete PostgreSQL suite require verification on the server. The focused tests use fixtures only within automated tests. Production reads fail closed on connection or identity errors.

ERP sales posting continues to require confirmed dispatch and the existing finance policy for supported domestic goods. Other tax treatments require an approved policy and implementation. Scanned purchase bills use the existing reviewed accounting workflow. Legacy uncertain claims without original ledger evidence require manual Day Book review and remain blocked from automatic retry.
