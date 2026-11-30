# Database dependency map — Stage A

See 01_PROJECT_AUDIT.md for exact tables, FK targets, deletion policies, nullability, decimal precision, constraints and indexes. Seed order below is a proposal for later approval. It creates no records.

## Dependency graph

1. Company, user, active company membership, permission definitions, roles and store membership. A shared store has its own action scope. QA/QC roles seeded by permission migration 0040 apply to companies/stores present when it runs. Later QA companies need explicit role provisioning.
2. Units and catalog lookup data, then products, materials, suppliers and customers. Validate unit dimension and company ownership. Product and material code prefixes must fit actual field length. Keep generated order/batch identifiers separate from fixture labels.
3. Purchase request and approval → purchase order → receipt → posted receipt movements → incoming QC eligibility. Preserve separate receipt and issue-eligible quantities. Use the receiving and lot-quality services.
4. Product → formula revision and lines → independent approval. Confirm sales order and choose a real product line. BatchPlan pins that line and formula revision and stores source snapshots. Allocate official numbering through the existing action, using the customer and company namespace.
5. Plan → requisition draft, submission and independent approval if used. Material issue draft and posting are separate. Issue posting changes warehouse availability and creates production custody. Consumption and disposal reduce custody. A held return restores issueable stock only after release. Do not subtract consumption again from warehouse stock.
6. Official BatchPlan number → BatchQualityCase using its plan FK. Typed QC, QA, COA and packaging actions have separate prerequisites. Persist BMR with the verified matching batch and packed unit. Finished goods posting depends on verified packed quantity and packaging state. Keep approved, rejected and pending cases separate.
7. FinishedGoodsStock → allocation rows linked to SalesOrderLine. The traced available-buffer computation subtracts allocations. Dispatch checks all lines and a valid saved completed invoice before recording shipment. Do not deduct stock a second time simply because dispatch is confirmed.
8. Invoice sheets link by company and order document key. Payment and cancellation paths observed in frontend state cannot supply a server ledger fixture.

## Constraints and gaps to check before seeding

- Keep QA Alpha and Beta company/store memberships and objects separate. Test the intended role against its authorized data.
- Reuse an idempotency key for one intended material issue or allocation. A different key represents a separate request. Post and approve through service actions so movements and audit records are produced.
- BatchQualityCase is one-to-one with BatchPlan. FinishedGoodsAllocation has protected stock and sales-order-line references, positive quantity and unique request UUID.
- Production status, invoice docs and dispatch include string-based order keys. Confirm canonical order IDs for these paths. Do not infer FK enforcement from the string value.
- Verify historical migration state, required permission and lookup data, and QA identity before designing final fixture writes.
- FLOW-01 Orders handoff still targets the inventory path in this source snapshot. The company workspace guard may redirect. Use authorized Common Inventory planning as a separate test path and record the Orders redirect as its own case.
- Review current dispatch transaction behavior before a concurrency case. Sequential dispatch success does not establish duplicate prevention.
