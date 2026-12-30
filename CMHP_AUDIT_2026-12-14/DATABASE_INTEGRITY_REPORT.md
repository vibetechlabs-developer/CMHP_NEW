# PostgreSQL integrity

Development database cmhp_new_dev, PostgreSQL 18.1. Read-only transactions with bounded statement and lock timeouts. Separate observations are snapshots, not a continuous monitor. No raw business data exported.

|Check|Result|
|---|---|
|User tables and storage|114 tables, 7,003 rows, 35 empty, 29,990,912 bytes including indexes and associated storage|
|Keys|114 primary keys, zero keyless tables, 298 foreign keys, 86 unique constraints|
|Validation|137 check and 1,241 not-null constraints. No unvalidated constraints in the public schema query.|
|Indexes|588, zero invalid. All 298 FK leading columns had a nonpartial index starting with that column. This does not establish query efficiency.|
|Orphans|298 single-column FK anti-joins, zero non-null orphan references|
|Duplicate groups|Zero normalized catalog material codes, per-company product codes, exact allocation numbers or company/order dispatch keys in development|
|Receipt comparison|42 POSTED lines with 42 movements, one DRAFT line without movement. Zero mismatches in quantity, material, unit, company or receipt ID.|
|Issue comparison|Four posted headers with four movements, 21 draft and one cancelled without movements. Zero mismatches in quantity, company, material or unit. There were no populated issue lines to test split reconciliation.|
|Stock sensitivity|34 store/company/material/unit groups. Zero negative all-receipt minus issue groups. Three negative if only explicit approvals are credited. No returns in this snapshot.|
|Dispatch|One company/order match. DRAFT plus DISPATCHED, blank batch, no matching allocation or order document.|
|Migration drift|165 migrations in code, 161 applied, four pending. See DB-01 and SEC-01.|
|Index footprint|Issue movement heap 8,192 bytes vs indexes 14,401,536 bytes. Catalog material heap 8,192 vs indexes 3,153,920. No maintenance performed.|

## Interpretation

Zero FK orphans does not establish validity of textual order identifiers, JSON fields, company consistency across independent FKs or cross-table release prerequisites. A single historical batch number does not validate high-volume uniqueness. No physical stock count, external invoice ledger or manufacturing weigh record was available for comparison. The signed aggregation is a ledger check, not physical stock certification.

Receipt and issue quantities use Decimal(14,3), receipt price Decimal(14,4). The dispatch validator mixes Decimal with binary float for editor compatibility. FIN-01 reproduced an adjustment defect, not a quantified binary rounding loss. Inspect MODEL_FIELDS.csv for nullable fields and cascade policies. BMRDocument.company is nullable and CASCADE while key inventory source relations use PROTECT. Company deletion was not exercised.

## Reproducibility

The companion READ_ONLY_CHECKS.md contains the aggregate queries. They do not repair, mark, reindex, vacuum or update records. The QA load plans in SCALABILITY_REPORT.md were collected separately.
