# CMHP Pharmaceutical ERP audit

**14 December 2026 · NOT READY · Approval required before changes**

Do not authorize pharmaceutical use of this build. The strongest evidence comes from isolated PostgreSQL reproductions. One order produced ten shipment confirmations. A rejected batch supplied 50 finished units through a draft manufacturing document. A viewer changed a quarantined receipt to approved. These are independent reasons to withhold release.

|Decision area|Evidence|Priority|
|---|---|---|
|Shipment integrity|Ten records and ten audit events for one order. No captured batch number despite a B12 allocation.|DSP-01, DSP-02|
|Release integrity|Order QA release succeeded without a batch case. Later QC rejection left positive QA and packaging flags. Physical certificate approval preceded QC and QA.|QA-01, QA-02, FG-01, COA-01|
|Material safety|36 of 42 receipt movements lack a quality decision. All 42 lack supplier lot text. Material issue is aggregated.|INV-01 to INV-03|
|Commercial records|A 106 invoice passed validation at zero. A locked invoice could be replaced after confirmation.|FIN-01, FIN-02|
|Deployment|Four pending migrations, including a role conversion affecting 13 active users. Nine fall through to restricted defaults in a read-only projection.|DB-01, SEC-01|

**25 findings** — 8 critical, 12 high, 4 medium and 1 low. Severity reflects business consequence and reproducibility. A risk does not establish harm in production.

Development inspection used read-only PostgreSQL queries against cmhp_new_dev. Production was neither accessed nor tested. Tests used disposable synthetic QA clusters. No migrations ran. Only audit artifacts were produced. The 229 tracked deletions under frontend were observed before audit file creation and left untouched.

## Read in order

1. [Release assessment](FINAL_PRODUCTION_READINESS_REPORT.md) and [remediation plan](REMEDIATION_PLAN.md)
2. [Finding-level evidence, reproduction and dependencies](BUG_AND_RISK_REGISTER.md)
3. [Inventory and batch safety](INVENTORY_AND_BATCH_SAFETY_REPORT.md), [workflow traces](FUNCTIONAL_WORKFLOW_REPORT.md) and [database](DATABASE_INTEGRITY_REPORT.md)
4. [Architecture](PROJECT_ARCHITECTURE.md), [module review](MODULE_AUDIT_REPORT.md), [API review](API_AUDIT_REPORT.md) and [security](SECURITY_AUDIT_REPORT.md)
5. [Performance](PERFORMANCE_AUDIT_REPORT.md), [scale](SCALABILITY_REPORT.md), [test evidence](TEST_EVIDENCE.md) and [recovery](BACKUP_AND_RECOVERY_REPORT.md)

The report covers the requested risk areas with explicit limitations. It does not certify regulatory compliance, the production environment or every end-to-end scenario.
