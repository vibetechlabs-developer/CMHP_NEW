# Module review

|Business scope|Modules reviewed|Evidence and conclusion|
|---|---|---|
|Organization and access|companies, users, permissions, stores, authentication|Identity, role and page tests passed on model schema. Scoped lot release and migration mapping remain unsafe. INV-01, SEC-01.|
|Master data|catalog, products, suppliers, customers|No duplicate normalized material or per-company product codes in development. Synthetic catalog searches breached the highest concurrency target. PERF-01.|
|Formula and imports|formulas, formula_imports, material_imports, product_imports|Formula approval and two import suites passed. Product import was inventoried without full functional execution.|
|Purchase and GRN|purchasing, receiving|Purchase request and order tests passed. Receiving needs the BAG test fixture. 42 posted lines matched receipts.|
|Warehouse|stock_movements, material_requisitions, store_preparation|Issue locking worked in a two-writer probe. Release and lot-level controls remain incomplete. No full store preparation to dispatch journey was demonstrated.|
|Planning|batch_plans, batch_register|Planning and number allocation tests passed. One development allocation is insufficient evidence for historical batch numbering across companies.|
|Production|bmr, stock_movements|Structured line versioning and custody events exist. JSON documents and draft reconciliation create separate risks. BMR-01, FG-01.|
|Quality|quality|Inspection, specification, quality case, COA, packaging, control sample and finished goods paths exist. Approval services do not all enforce the same requirements.|
|Commercial|quotations, sales_orders, bmr|Sales tests passed. Dispatch duplication, lost lot evidence and invoice mutability reproduced. No independent quotation-to-payment certification.|
|Audit and shared APIs|audit, common|Audit events exist. Ten duplicate confirmations generated ten business events. Database privileges require review.|
|HR|hrms|Employee shifts and settings schema pending. Payroll correctness was not tested.|
|Client and reporting|frontend-junior/src/features and src/store|328 tests passed. Dispatch reads a general alias while confirmation uses a company path. Browser-to-database reconciliation remains open.|

## Discovery issue disposition

|Original ID|Investigation outcome|
|---|---|
|P0-01|DB-01 and SEC-01 confirmed with graph, catalog and role projection.|
|P0-02|SEC-02 confirmed seven tracked artifacts. No proof of external disclosure.|
|P0-03|TEST-01 separates old errors, current test results and omitted database prerequisites.|
|P1-01|ARCH-01 compares both clients and records working-tree deletions.|
|P1-02|ARCH-02 groups aliases by callback. No bypass inferred from aliases.|
|P1-03|DB-02 identifies index allocation. Downgraded to low.|
|P1-04|QA-01 to QA-03, FG-01, COA-01 and INV-01 trace live implementations with synthetic evidence.|
|P1-05|PERF-01 and PERF-02 plus synthetic scale experiments.|
|P1-06|ARCH-02 and import map document coupling.|
|P1-07|TEST-01 and test report provide measured counts. Line and branch percentages remain unknown.|

The named modules have different levels of assurance. Inventory-only domains include broad reporting, notifications and any external finance or disaster-recovery services. No feature was classified as absent solely from an empty table.
