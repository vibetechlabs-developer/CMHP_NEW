# Scalability and test boundaries

Only temporary PostgreSQL clusters received generated data and concurrent work. No development or production load testing occurred.

|Dimension|Synthetic volume|Interpretation|
|---|---:|---|
|Products|4,000 added|Product and material search cluster|
|Raw and packaging materials|10,000 and 5,000 added|Search cluster|
|Suppliers and customers|2,000 and 5,000 added|Separate volume cluster|
|Batch plans|50,002 total|Plan rows, not complete manufactured batch histories|
|Receipt movements|100,001 total|Repeated receipt context, distinct receipt line keys|
|Sales orders|101,002 total|Primarily cloned headers. No equivalent 100,000 purchase lifecycle run|
|Quality decisions|500,001 total|Highly skewed decision history, not 500,001 distinct releases|

## SQL evidence

Synthetic inserts used typed tables generated from the model schema and repeated fixtures. After ANALYZE, three isolated EXPLAIN ANALYZE observations returned the following. No analogous load or EXPLAIN ANALYZE ran on development.

|Query shape|Top node|Rows returned|Execution ms|
|---|---|---:|---:|
|Company sales order IDs by created_at and id descending|Sort|101,001|267.369|
|Store receipt quantity grouped by material, unit and source company|Aggregate|1|105.799|
|Most recent decision for a single heavily populated case|Limit|1|274.011|

These are single SQL observations. The quality probe omitted the normal decision type filter. Do not extrapolate it to an entire API. Investigate compound access paths only after measuring realistic selectivity. Review incremental stock projections against immutable movements if aggregate costs become material.

## Missing load evidence

The search experiment covers 10, 25, 50 and 100 concurrent workers. There was no sustained mixed traffic, distributed deployment, full 100-user write matrix or real browser rendering measurement. Database CPU, peak memory, pool utilization, deadlock counters and production slow-query history were not captured. Separate fixtures do not equal all target workloads operating together. Planned acceptance tests should include multi-lot allocation, concurrent invoice edits, production completion, retests during dispatch, sustained traffic and reconciliation after failures. Use the requested P95 limits of 500 ms for standard APIs and 1 s for searches and transactions, error rate below 1% and zero incorrect stock or release outcomes.
