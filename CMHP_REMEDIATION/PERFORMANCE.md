# Synthetic performance evidence

Run from D:/CMHP_NEW using `venv/Scripts/python.exe -B -u backend/scripts/qa_isolated_suite.py search`. The runner uses an ephemeral PostgreSQL 18 cluster on Windows with 125 permitted connections, 40 MB shared buffers and synchronous commit off. It migrates a clean database, adds 15,000 materials and 4,000 products to synthetic fixtures, analyzes both tables and runs synchronized DRF requests. No existing database receives load.

## Final measured P95 in milliseconds

|View|Queries on warm-up|10 workers|25 workers|50 workers|100 workers|Target|
|---|---:|---:|---:|---:|---:|---:|
|ProductListCreateView|4|82.0|244.3|509.9|1397.2|<1000|
|MaterialListCreateView|2|101.6|226.4|578.4|1009.7|<1000|
|MaterialDetailView|1|34.8|206.0|404.3|657.8|<500|

555 timed requests returned 200. All three goals were missed at 100 workers. The preceding trial with correlated revision checks on all product searches measured 161.9, 450.3, 2110.1 and 2548.3 ms P95. Those numbers are sensitive to local resource contention. The final implementation limits state lookups to the page, using a correlated status predicate only when filtering by QA state. Catalog searches also avoid redundant DISTINCT. The numerical improvement between trials cannot be attributed exclusively to code changes.

The test times view execution through response rendering on already connected threads. It uses one synchronized burst per concurrency level, an authenticated synthetic administrator, page size 25 and substring 9999. That search has no matches among the generated products and one matching material. The detail request reads that material. P95 uses nearest rank. End-to-end latency, connection establishment, TLS, JWT verification, frontend rendering, production data distribution, write contention, deep pagination and sustained throughput are outside these timings. No production capacity claim follows from them. Repeat with positive, broad and negative search results under a representative application server and connection pool before approving capacity.

## Index and query decisions

Simplified substring probes on upper(name) and upper(code) both used sequential scans. The final material probe took 6.053 ms and the product probe 1.590 ms. These are separate SQL samples, not the whole ORM plan. Local application control blocked the optional pg_trgm extension library. No extension policy was bypassed. No additional search index has been validated. Test an approved trigram strategy on matching expressions in an isolated representative environment, then compare plans, paging and write overhead. Profile worker CPU, connection waiting and serialization alongside SQL.

|Read-only development observation|Indexes|Reported scans|Observed index bytes|
|---|---:|---:|---:|
|Materials|6|2|3,006,464|
|Products|5|0|81,920|
|Sales orders|6|0|98,304|
|Material issue movements|9|2|14,401,536|

Counters cover an unknown statistics interval. Protect constraints and foreign-key access paths. Measure over a full business cycle before approving index changes. No existing index was removed.

Dispatch tracking filters by company, order, status, dates, product and batch in SQL before paginating and fetching related data. The browser test checks disappearance after confirmation. The large historical dispatch workload and records-screen per-order certificate lookup cost are still unmeasured.
