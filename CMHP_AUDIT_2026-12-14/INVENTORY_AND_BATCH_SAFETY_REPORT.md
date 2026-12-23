# Inventory and batch safety

**Release gate failed.** The application protects some quantity updates but cannot currently demonstrate that the quantity belongs to an approved, traceable lot through shipment.

|Control|Assessment|Evidence|
|---|---|---|
|New receipts quarantined|Observed|New synthetic receipt entered UNDER_TEST.|
|Independent release of materials|Failed|INV-01 allowed a viewer to approve.|
|Rejected and quarantined material|Partial|Explicit UNDER_TEST, ON_HOLD and REJECTED excluded from eligible receipts. Missing decisions remain eligible.|
|Expired material prevented|Unproven|INV-03 lacks receipt-level expiry and lot-specific issue matching.|
|Negative balances prevented|Bounded evidence|Two drafts of 40 competed against 60. One posted and one raised ValidationError. No negative historical aggregate.|
|Material reservation and custody|Partial|Issue locks material IDs in sorted order and tracks previously claimed amounts in the slip. Custody records consumption, classifications and returns. Physical lot selection remains unverified.|
|Batch numbering|Bounded evidence|33 numbering tests passed. A quality case required an allocation in the tested workflow.|
|Independent QA|Failed|QA-01 and QA-03.|
|Retest or hold propagation|Failed|QA-02 and FG-01.|
|Packaging reconciliation|Failed|Draft JSON with 50 units passed after rejection.|
|Allocation quantity|Partial|Stock and sales order row locks, unique request ID, product and unit checks. No competing allocation stress proof.|
|Duplicate dispatch|Failed|Ten records for a single confirmed order.|
|Recall trace|Failed|DSP-02 and INV-03. Allocations held B12 but the dispatch batch was blank.|
|Physical return or cancellation|Unverified|A cancelled raw issue had no movement. Finished stock reversal checks allocations. A validated shipment return and quarantine workflow remains to be shown.|

## Required release test

Use two lots of one material, one approved and one held. Include different expiries, two companies sharing a store, a partial issue, a return requiring disposition, a production loss, two packed lots and a split order. Reconcile each receipt to issue, custody, consumption, waste, returned quantity, signed packed yield, allocation and dispatch. Demonstrate both forward recall and reverse trace without free-text matching. Repeat after retest, withdrawal and retry. Require zero unauthorized transitions and one immutable shipment event per authorized identity.
