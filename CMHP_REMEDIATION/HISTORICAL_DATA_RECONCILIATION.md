# Historical reconciliation · 15 December 2026

**Hold for independent review.** Local development database cmhp_new_dev only. Queries ran in read-only repeatable-read transactions with an eight-second statement timeout. The primary snapshot assigned ordinal aliases within each entity, ordered by primary key for movements and users and by first encounter for related records. A separate read-only query cross-checked GRN fields and dispatch event metadata. No names, commercial references, raw IDs or credential values are included. Aliases apply only to this snapshot. An authorized custodian can reproduce the ordering against the same snapshot before reconciling signed source evidence.

## Shipment exception

|Dispatch|Company|Order|State|Stage|Batch|Order documents|Allocations|Events|
|---|---|---|---|---|---|---|---|---|
|X1|C1|O1|DRAFT|DISPATCHED|blank|0|0|1|

The one matching DISPATCH_CONFIRM event has the same actor and calendar date as the dispatch. This establishes consistency between those two rows only. No matching order document by numeric order ID or dispatch reference and no allocation through order lines were found. The records cannot establish whether goods moved, when the order entered DRAFT or which batch was shipped. Sales and the customer must confirm shipment, proof of delivery and invoice. QA must reconcile the signed batch release, COA and custody records before any corrective entry or recall decision. Do not confirm again to repair the history. OrderDispatchConfirmActionView.post checks CONFIRMED before retry handling and refuses contradictory shipment state. The new company/order uniqueness constraint is absent here.

## Receipt exceptions

All 42 movements have posted GRNs and either a purchase order link or a supplier name. Both movement and source line lot references were blank in every case. Inspection count across the local inspection table was zero. This is an evidence gap, not an inference about feature availability. The service implementation and synthetic inspection workflow were verified separately. The two date columns are pending. No historic expiry was inferred.

* L1–L36 require original supplier documents, identity and expiry or retest evidence, plus signed QC disposition. Missing status is not approval.
* L37–L42 carry APPROVED flags without a linked submitted inspection. QC must reconcile the original observation sheets, signer and lot with the customer. Do not treat these flags as sufficient for new use.
* For every row, obtain the original GRN, supplier lot label, analytical record and date evidence. QA owns exception disposition. Until authorized reconciliation, zero of the 42 meets the current release gate. This is a projected eligibility result after schema alignment. The current unmigrated database cannot run the updated application safely.

|Lot alias|GRN|Line|Group|Qty|Supplier lot|QC flag|Submitted|
|---|---|---|---|---|---|---|---|
|L1|G1|Line1|C1/S1/M1/B1|1000.000|blank|missing|no|
|L2|G2|Line2|C1/S1/M1/B2|8300.000|blank|missing|no|
|L3|G3|Line3|C1/S1/M2/B1|9000.000|blank|missing|no|
|L4|G4|Line4|C1/S1/M3/B2|9000.000|blank|missing|no|
|L5|G5|Line5|C1/S1/M4/B2|9000.000|blank|missing|no|
|L6|G6|Line6|C1/S1/M2/B2|9000.000|blank|missing|no|
|L7|G7|Line7|C1/S1/M5/B2|9000.000|blank|missing|no|
|L8|G8|Line8|C1/S1/M6/B2|9000.000|blank|missing|no|
|L9|G9|Line9|C1/S1/M7/B1|100.000|blank|missing|no|
|L10|G10|Line10|C1/S1/M8/B2|100.000|blank|missing|no|
|L11|G11|Line11|C1/S1/M9/B1|100.000|blank|missing|no|
|L12|G12|Line12|C1/S1/M10/B2|100.000|blank|missing|no|
|L13|G13|Line13|C1/S1/M11/B2|100.000|blank|missing|no|
|L14|G14|Line14|C1/S1/M7/B2|100.000|blank|missing|no|
|L15|G15|Line15|C1/S1/M12/B2|100.000|blank|missing|no|
|L16|G16|Line16|C1/S1/M13/B2|1000.000|blank|missing|no|
|L17|G17|Line17|C1/S1/M14/B2|1000.000|blank|missing|no|
|L18|G18|Line18|C1/S1/M9/B2|1000.000|blank|missing|no|
|L19|G19|Line19|C1/S1/M15/B2|100.000|blank|missing|no|
|L20|G20|Line20|C1/S1/M9/B2|90.000|blank|missing|no|
|L21|G21|Line21|C1/S1/M12/B3|100.000|blank|missing|no|
|L22|G22|Line22|C1/S1/M9/B2|1000.000|blank|missing|no|
|L23|G23|Line23|C1/S1/M9/B2|900.000|blank|missing|no|
|L24|G24|Line24|C1/S1/M9/B2|100000.000|blank|missing|no|
|L25|G25|Line25|C1/S1/M12/B3|1000.000|blank|missing|no|
|L26|G26|Line26|C1/S1/M7/B3|100.000|blank|missing|no|
|L27|G27|Line27|C1/S1/M12/B3|114.000|blank|missing|no|
|L28|G28|Line28|C1/S1/M12/B1|90.000|blank|missing|no|
|L29|G29|Line29|C1/S1/M16/B2|9.000|blank|missing|no|
|L30|G30|Line30|C1/S1/M17/B2|9.000|blank|missing|no|
|L31|G31|Line31|C1/S1/M18/B2|8.000|blank|missing|no|
|L32|G32|Line32|C1/S1/M19/B2|9.000|blank|missing|no|
|L33|G33|Line33|C1/S1/M20/B2|9.000|blank|missing|no|
|L34|G34|Line34|C1/S1/M21/B2|9.000|blank|missing|no|
|L35|G35|Line35|C1/S1/M22/B1|1.000|blank|missing|no|
|L36|G36|Line36|C1/S1/M1/B2|1000.000|blank|missing|no|
|L37|G37|Line37|C1/S1/M15/B2|9000.000|blank|APPROVED|no|
|L38|G38|Line38|C1/S1/M23/B2|22500.000|blank|APPROVED|no|
|L39|G39|Line39|C1/S1/M24/B1|22.500|blank|APPROVED|no|
|L40|G40|Line40|C1/S1/M25/B1|10.000|blank|APPROVED|no|
|L41|G41|Line41|C1/S1/M26/B2|22500.000|blank|APPROVED|no|
|L42|G42|Line42|C1/S1/M27/B1|36.000|blank|APPROVED|no|

## Historical withdrawals

|Issue movement|Issue header|Group|Qty|Plan|Sales order|Source split|
|---|---|---|---|---|---|---|
|I1|H1|C1/S1/M1/B1|300.000|-|-|unresolved|
|I2|H2|C1/S1/M2/B1|9000.000|-|-|unresolved|
|I3|H3|C1/S1/M4/B2|9.000|-|-|unresolved|
|I4|H4|C1/S1/M4/B2|9.000|-|-|unresolved|

Four production custody rows exist. No release-ready return credit was found. None of the four issues has a plan or order foreign key. The new split table does not exist on this database. Warehouse and production must independently match original issue slips, physical bins, weighment and consumption records to supplier lots and the relevant manufacturing batch. Do not distribute issues across historical receipts by assumed FIFO or FEFO. The data do not support attributing any of these issues to X1.

## Movement reconciliation

The group is company/store/material/base-unit alias. Quantities retain their native units. Gross less issues plus released returns gives ledger net. Flag-only net substitutes approved-flag receipts and is a diagnostic counterfactual. Negative amounts are evidence deficits, not proof of negative physical stock. Three of 34 groups have deficits. Never sum unrelated units or use either balance as release authority.

|Group|Receipts|Approved flag|Issued|Released returns|Ledger net|Flag-only net|
|---|---|---|---|---|---|---|
|C1/S1/M1/B1|1000.000|0|300.000|0|700.000|-300.000|
|C1/S1/M1/B2|9300.000|0|0|0|9300.000|0|
|C1/S1/M2/B1|9000.000|0|9000.000|0|0.000|-9000.000|
|C1/S1/M3/B2|9000.000|0|0|0|9000.000|0|
|C1/S1/M4/B2|9000.000|0|18.000|0|8982.000|-18.000|
|C1/S1/M2/B2|9000.000|0|0|0|9000.000|0|
|C1/S1/M5/B2|9000.000|0|0|0|9000.000|0|
|C1/S1/M6/B2|9000.000|0|0|0|9000.000|0|
|C1/S1/M7/B1|100.000|0|0|0|100.000|0|
|C1/S1/M8/B2|100.000|0|0|0|100.000|0|
|C1/S1/M9/B1|100.000|0|0|0|100.000|0|
|C1/S1/M10/B2|100.000|0|0|0|100.000|0|
|C1/S1/M11/B2|100.000|0|0|0|100.000|0|
|C1/S1/M7/B2|100.000|0|0|0|100.000|0|
|C1/S1/M12/B2|100.000|0|0|0|100.000|0|
|C1/S1/M13/B2|1000.000|0|0|0|1000.000|0|
|C1/S1/M14/B2|1000.000|0|0|0|1000.000|0|
|C1/S1/M9/B2|102990.000|0|0|0|102990.000|0|
|C1/S1/M15/B2|9100.000|9000.000|0|0|9100.000|9000.000|
|C1/S1/M12/B3|1214.000|0|0|0|1214.000|0|
|C1/S1/M7/B3|100.000|0|0|0|100.000|0|
|C1/S1/M12/B1|90.000|0|0|0|90.000|0|
|C1/S1/M16/B2|9.000|0|0|0|9.000|0|
|C1/S1/M17/B2|9.000|0|0|0|9.000|0|
|C1/S1/M18/B2|8.000|0|0|0|8.000|0|
|C1/S1/M19/B2|9.000|0|0|0|9.000|0|
|C1/S1/M20/B2|9.000|0|0|0|9.000|0|
|C1/S1/M21/B2|9.000|0|0|0|9.000|0|
|C1/S1/M22/B1|1.000|0|0|0|1.000|0|
|C1/S1/M23/B2|22500.000|22500.000|0|0|22500.000|22500.000|
|C1/S1/M24/B1|22.500|22.500|0|0|22.500|22.500|
|C1/S1/M25/B1|10.000|10.000|0|0|10.000|10.000|
|C1/S1/M26/B2|22500.000|22500.000|0|0|22500.000|22500.000|
|C1/S1/M27/B1|36.000|36.000|0|0|36.000|36.000|

The issue service checks the submitted inspection, decision metadata, supplier, matching lot, expiry and retest before selecting FEFO splits. See test_material_issues for missing decision and cutoff cases, test_release_trace for actual linked movement and test_dispatch_invoice for DRAFT refusal. No business record was modified.
