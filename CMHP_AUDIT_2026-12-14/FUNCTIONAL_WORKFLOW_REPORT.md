# Functional workflow evidence

Read each result at the stated layer. A passing test file does not imply that all workflows pass.

|Path|Observed controls|Evidence and remaining gap|
|---|---|---|
|Purchase request → PO → GRN|Purchase request and order suites, issued PO snapshot and post_goods_receipt create receipt movements.|125 request and 94 PO tests passed. Synthetic receiver created an UNDER_TEST receipt. Reposting and rollback tests passed. Independent QC release failed INV-01.|
|Receipt → quarantine → availability → issue|create_receipt_in_movements establishes quarantine. submit_incoming_inspection requires observations. The separate status setter changes eligibility.|75 inspection tests passed. Approval was possible without submission. No positive release proof for 36 old movements.|
|Planning → production → custody|create_batch_plan and allocate_batch_number create a numbered plan. create_bmr locks the plan. post_material_issue locks materials and enforces net quantity. record_production_consumption records custody events.|49 plan, 33 numbering, 16 BMR and four custody tests passed. A complete signed yield reconciliation remains unproven.|
|QC → QA → retest|BatchQualityCase stores decisions and versions. The normal QA service requires latest QC approval.|One of ten simultaneous same-version decisions succeeded. Nine conflicted. Sequential rejection left QA approved. Order-level release accepted no QC.|
|COA → verification → package|record_coa_decision requires QA. Packaging decision checks release and COA. Attachment service computes file hash and records versions.|Separate attachment approval set COA APPROVED while QC and QA remained PENDING. Download authorization and content fidelity were not fully tested.|
|Finished goods → allocation|FinishedGoodsAllocationView.post locks stock and order, validates matching product and unit, bounds quantity and checks request ID. reverse_finished_goods_stock rejects allocated stock.|Posting from rejected QC and draft BMR succeeded. No full concurrent allocation, deallocation or dispatch return test was completed.|
|Sales → dispatch → invoice|confirm_sales_order, stage readiness, per-line allocation coverage and invoice validator exist. The application checks a saved invoice before confirming dispatch.|Ten concurrent confirmations succeeded for one order. Invoice evidence could then be overwritten. The return-to-production view blocks physical dispatch. This is not proof of a completed shipment reversal workflow.|
|Invoice → ledger → settlement|Invoice data is stored in OrderDocumentRecord. Goods receipts support supplier invoice references. The scanned Django routes and model names do not independently establish accounting integration.|No verified journal, payment posting, reconciliation, tax return or external accounting round trip. Obtain the finance system boundary and reconcile a synthetic sale and purchase before sign-off.|

## Failure and cancellation evidence

See test_material_issues.py for double posting and overissue checks, test_stock_movements.py for rollback on audit failure, test_batch_quality.py for negative release checks and test_dispatch_invoice.py for invalid sheet handling. The custom tests exposed cases outside those assertions. OrderReturnToProductionActionView.post blocks physically dispatched orders and updates document locks for permitted returns. No physical inventory reversal was inferred from a status update. No actual shipment, payment or external notification was sent.
