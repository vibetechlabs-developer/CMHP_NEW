# API performance

Synthetic in-process DRF views with rendered responses, PostgreSQL 18.1 on the same host and one warm-up per view. APIRequestFactory with forced authentication excluded network, web workers, middleware and real login. Each worker connected before a barrier. Latency includes the view and rendering. Throughput includes worker and connection setup and teardown, so is a burst completion rate. Each row is one burst, nearest-rank percentiles. Concurrent local QA processes could compete for resources.

|Search|Workers|Mean ms|P50|P95|P99|Burst requests/s|HTTP errors|
|---|---:|---:|---:|---:|---:|---:|---:|
|Product|10|148.8|154.0|186.8|186.8|11.05|0|
|Product|25|449.1|448.3|644.5|647.1|10.25|0|
|Product|50|645.1|619.6|969.9|1085.0|14.16|0|
|Product|100|1347.0|1187.0|2541.7|2763.7|15.36|0|
|Material|10|204.6|187.6|297.7|297.7|7.87|0|
|Material|25|289.4|285.9|381.3|400.3|15.19|0|
|Material|50|666.1|691.3|899.8|979.7|16.33|0|
|Material|100|1266.3|1215.4|1988.6|2209.3|15.95|0|

All 370 measured responses returned HTTP 200. Search=9999 and page_size=25 is a selective probe that can return no products. Four queries on the product warm-up, two for materials. Both 100-worker bursts exceeded the initial one-second list target. The 50-worker product result had about 30 ms of margin. This is insufficient to size a production system.

## Transactions

|Probe|Outcome|Mean / P95 ms|
|---|---|---|
|Two issue writers|One posted, one validation rejection|180.6 / 207.7|
|Ten simultaneous QC decisions|One HOLD, nine version conflicts|72.8 / 81.5|
|Ten dispatch confirmations|Ten HTTP successes, ten rows instead of one|877.4 / 959.9|

Fast duplicate confirmations are a correctness failure. Expected version conflicts are business controls. Small samples cannot establish tail guarantees or deadlock freedom.

## Imports and tracking

The 2,000-row material import test measured ten preview queries in 0.220 s and 18 commit queries in 0.627 s. The 100-formula, 500-line test measured 20 preview queries in 0.156 s and 32 commit queries in 0.326 s. These tests ran on synthetic QA only. Tracking for a single dispatch fixture returned one row in 0.362 s and 12 queries. Another company with 1,001 mostly line-free orders and a selective search took 0.290 s and 11 queries. Different fixtures prevent direct speed comparison. No broad N+1 conclusion is warranted.
