# Search and API performance · 15 December 2026

## Decision

All 555 final timed requests returned HTTP 200. The three views met their targets through 50 workers. At 100 workers product search missed the 1,000 ms goal at 1,178.5 ms P95. Material search measured 858.7 ms against 1,000 ms and material detail measured 488.8 ms against 500 ms. All three exceeded their goals under the earlier contended run. Keep PERF-01 open. This is a capacity experiment in isolated QA. No production or development database received load. No extension, persistent index, schema or matching rule was changed.

## Final run with the other suites idle

One synchronized request per worker per burst, nearest-rank percentiles in milliseconds. Throughput is completed requests per wall second including thread and connection setup. Timers start after each worker has connected and crossed the barrier, covering DRF execution and rendering. The two metrics intentionally have different time boundaries.

|View|Workers|P50|P95|P99|Requests/s|Errors|Target|
|---|---|---|---|---|---|---|---|
|ProductListCreateView|10|82.0|111.7|111.7|24.7|0|Pass|
|ProductListCreateView|25|192.0|252.1|252.1|32.1|0|Pass|
|ProductListCreateView|50|449.9|582.9|614.7|31.81|0|Pass|
|ProductListCreateView|100|932.2|1178.5|1249.4|26.88|0|Miss|
|MaterialListCreateView|10|117.1|143.6|143.6|21.11|0|Pass|
|MaterialListCreateView|25|175.8|236.9|237.3|30.37|0|Pass|
|MaterialListCreateView|50|349.3|510.1|526.1|34.13|0|Pass|
|MaterialListCreateView|100|652.4|858.7|911.7|35.13|0|Pass|
|MaterialDetailView|10|36.9|60.2|60.2|36.09|0|Pass|
|MaterialDetailView|25|83.1|115.8|145.4|40.4|0|Pass|
|MaterialDetailView|50|158.8|263.6|299.0|41.9|0|Pass|
|MaterialDetailView|100|263.4|488.8|608.7|41.56|0|Pass|

The test uses a new PostgreSQL 18 cluster on the local Windows machine, 125 permitted connections, 40 MB shared buffers and synchronous commit off. A synthetic privileged user is force-authenticated. The runner adds 15,000 materials and 4,000 products, analyzes their tables and queries 9999 with page size 25. Among the generated rows this matches one material and no products. The standard request is a single material detail. This does not test TLS, browser rendering, worker pools, real user authentication, production cardinality or a sustained mixed workload.

## Earlier trial during other QA work

|View|Workers|P50|P95|P99|Requests/s|Errors|Target|
|---|---|---|---|---|---|---|---|
|ProductListCreateView|10|128.8|178.8|178.8|18.92|0|Pass|
|ProductListCreateView|25|381.3|486.2|496.7|18.48|0|Pass|
|ProductListCreateView|50|721.2|1118.9|1212.6|16.88|0|Miss|
|ProductListCreateView|100|1799.1|2519.3|2743.1|15.24|0|Miss|
|MaterialListCreateView|10|184.8|298.9|298.9|13.07|0|Pass|
|MaterialListCreateView|25|284.0|397.2|408.4|19.51|0|Pass|
|MaterialListCreateView|50|567.9|756.1|909.1|19.19|0|Pass|
|MaterialListCreateView|100|1383.1|2066.3|2099.5|17.63|0|Miss|
|MaterialDetailView|10|84.1|466.3|466.3|10.82|0|Pass|
|MaterialDetailView|25|153.7|269.5|295.7|22.26|0|Pass|
|MaterialDetailView|50|230.2|548.9|572.2|22.45|0|Miss|
|MaterialDetailView|100|581.2|1146.0|1433.1|21.7|0|Miss|

Do not interpret the difference between trials as a code speedup. The intervening application change affects returns, not search. The earlier 14 December 100-worker figures were 1,397.2 ms for product search, 1,009.7 ms for material search and 657.8 ms for material detail. Test hosts, caches and resource contention can change these observations.

## Query and index decisions

* ProductListCreateView applies the company scope and reads only the visible products' distinct formula states on an ordinary page. MaterialListCreateView avoids redundant DISTINCT on the ordinary path. On a broad QA search, query counts for 1 versus 25 rows were 6 and 6 for products and 2 and 2 for materials. No growing per-row query count was observed in that comparison. Supplier and date filters and unrelated record screens are outside that result.
* Actual ORM statements were captured for short and broad pages. EXPLAIN ANALYZE with BUFFERS on their search SELECTs showed sequential counts and different plans for the ordered page. A filtered count can still scan the table even when the page uses an index. Plan timing excludes Python scheduling and response serialization.
* In an isolated transaction, standard upper(code) and upper(name) text_pattern_ops B-tree indexes were tried on each synthetic table, followed by ANALYZE and rollback. No trial index remained. Exact code equality, prefix QA999 and substring 999 have different semantics. Only the prefix case benefited from the trial indexes as a search path. Replacing contains with starts-with would silently remove valid matches. No pg_trgm or additional dependency was introduced.
* A second comparison tested a window count against separate count/page queries and compared offset 3000 with the next 25 rows after the preceding code/ID cursor. The ordered IDs were asserted equal for that fixture. Cursor navigation would require client changes and stable sorting. It cannot replace arbitrary numbered page access transparently. The material seek took 0.117 ms versus 19.653 ms with offset, excluding the cost of locating the anchor. The material window query took 12.324 ms versus 13.104 plus 15.44 ms separately. These are simplified SQL probes. Before implementation, test empty pages, filtered counts and stable cursor semantics against the actual ORM and clients.
* Total database counters include migration, seeding and benchmark activity, and may lag. Shared hits are buffer accesses rather than unique pages. CPU, memory high-water mark and per-request lock waits were not measured. These data cannot support a production sizing claim.

## Historical index review

|Local table|Indexes|Cumulative scans observed|Index bytes|
|---|---|---|---|
|catalog_material|6|0|3006464|
|products_product|5|0|81920|
|sales_orders_salesorder|6|0|98304|
|stock_movements_materialissuemovement|9|0|14401536|

Read-only scan counters in this sample differ from yesterday. Their reset window and representativeness are unknown. No bloat or redundant index can be inferred. Require the DBA to identify constraint dependencies and observe actual execution over a complete business cycle. Do not remove indexes from this snapshot.

## Next controlled experiment

Use an approved isolated deployment replica with realistic catalog and tracking histories. Separate connection and worker queue delays, collect per-query CPU and lock metrics and repeat bursts with positive, negative, broad and deep-page queries. Validate result equivalence before changing search semantics, count contracts or pagination. Require standard P95 below 500 ms and search/list P95 below 1,000 ms at the agreed load.

## Captured plan notes

ORM lines contain view, search term, requested size, returned rows and query count. Query lines give operation, execution ms, buffer hits and reads followed by plan nodes. ALT lines give relation, index trial phase, predicate, rows, execution ms, shared hits and nodes. PAGE lines give relation, method, execution ms, shared hits and nodes.

```text
ORM ProductListCreateView 9999 25 0 4
query count 4.74 61 0 Aggregate Seq Scan
ORM ProductListCreateView QA 1 1 6
ORM ProductListCreateView QA 25 25 6
query count 3.155 61 0 Aggregate Seq Scan
query page 0.349 12 0 Limit Incremental Sort Nested Loop Nested Loop Index Scan Materialize Index Scan Memoize Index Scan
ORM MaterialListCreateView 9999 25 1 2
query count 13.897 220 0 Aggregate Seq Scan
query page 16.055 3114 0 Limit Incremental Sort Nested Loop Nested Loop Index Scan Index Scan Memoize Index Scan
ORM MaterialListCreateView QA 1 1 2
ORM MaterialListCreateView QA 25 25 2
query count 6.796 220 0 Aggregate Seq Scan
query page 0.256 11 0 Limit Incremental Sort Nested Loop Nested Loop Index Scan Index Scan Memoize Index Scan
ALT catalog_material before infix 24.0 15.807 220 Seq Scan
ALT catalog_material before prefix 11.0 11.636 220 Seq Scan
ALT catalog_material before exact 1.0 0.044 3 Index Scan
ALT catalog_material after infix 24.0 8.874 220 Seq Scan
ALT catalog_material after prefix 11.0 0.675 2 Bitmap Heap Scan BitmapOr Bitmap Index Scan Bitmap Index Scan
ALT catalog_material after exact 1.0 0.035 3 Index Scan
ALT products_product before infix 4.0 2.553 61 Seq Scan
ALT products_product before prefix 1.0 2.756 61 Seq Scan
ALT products_product before exact 1.0 0.097 8 Index Scan
ALT products_product after infix 4.0 3.364 61 Seq Scan
ALT products_product after prefix 1.0 0.224 1 Bitmap Heap Scan BitmapOr Bitmap Index Scan Bitmap Index Scan
ALT products_product after exact 1.0 0.05 5 Index Scan
trial indexes remaining 0
QA database cumulative count/temp bytes/blocks read/hits (1, Decimal('0'), Decimal('745'), Decimal('1788968'))
PAGE products_product window 3.865 61 Limit Sort WindowAgg Seq Scan
PAGE products_product count 2.57 61 Aggregate Seq Scan
PAGE products_product page 2.397 61 Limit Sort Seq Scan
PAGE products_product offset 5.255 61 Limit Sort Seq Scan
PAGE products_product seek 1.278 27 Limit Sort Bitmap Heap Scan Bitmap Index Scan
PAGE catalog_material window 12.324 220 Limit Sort WindowAgg Seq Scan
PAGE catalog_material count 13.104 220 Aggregate Seq Scan
PAGE catalog_material page 15.44 3112 Limit Incremental Sort Index Scan
PAGE catalog_material offset 19.653 220 Limit Sort Seq Scan
PAGE catalog_material seek 0.117 10 Limit Incremental Sort Index Scan
```

## Reproduction

Run the search command in FINAL_TEST_EVIDENCE.md. To reproduce the extra plan probes, indent the following at the end of its search branch inside a disposable copy of the QA runner. The index trial runs solely in the disposable cluster.

```python
def profile(view,kw,term,size):
    factory=APIRequestFactory()
    request=factory.get('/',{'page_size':size,'search':term})
    force_authenticate(request,user=q.superuser)
    with CaptureQueriesContext(connection) as queries:
        resp=view.as_view()(request,**kw)
        resp.render()
        assert resp.status_code==200
    print("ORM",view.__name__,term,size,len(resp.data["results"]),len(queries))
    if size!=25:return
    for query in queries:
        sql=query['sql']
        if not sql.startswith('SELECT') or 'UPPER(' not in sql:continue
        with connection.cursor() as cur:
            cur.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "+sql)
            plan=cur.fetchone()[0][0]
            print("query","count" if "COUNT(" in sql else "page",plan["Execution Time"],plan["Plan"]["Shared Hit Blocks"],plan["Plan"]["Shared Read Blocks"],nodes(plan["Plan"]))
def nodes(p):
    return ' '.join([p['Node Type']]+[nodes(n) for n in p.get('Plans',[])])
for v,k in [(ProductListCreateView,dict(company_id=q.company.pk)),(MaterialListCreateView,{})]:
    for term,size in [('9999',25),('QA',1),('QA',25)]:profile(v,k,term,size)
with transaction.atomic(), connection.cursor() as cur:
    for tbl in ('catalog_material','products_product'):
        for step in ['before','after']:
            if step=='after':
                for field in ['code','name']:
                    cur.execute('CREATE INDEX qa_'+tbl+'_'+field+' ON '+tbl+' (upper('+field+') text_pattern_ops)')
                cur.execute('ANALYZE '+tbl)
            for kind,pred in [('infix',"upper(code) LIKE '%999%' OR upper(name) LIKE '%999%'"),('prefix',"upper(code) LIKE 'QA999%' OR upper(name) LIKE 'QA999%'"),('exact',"code = 'QA999'")]:
                cur.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) SELECT id FROM "+tbl+" WHERE "+pred)
                plan=cur.fetchone()[0][0];p=plan['Plan']
                print('ALT',tbl,step,kind,p['Actual Rows'],plan['Execution Time'],p['Shared Hit Blocks'],nodes(p))
    transaction.set_rollback(True)
with connection.cursor() as cur:
    cur.execute("select count(*) from pg_indexes where indexname like 'qa_%_code' or indexname like 'qa_%_name'")
    print("trial indexes remaining",cur.fetchone()[0])
    cur.execute("select count(*),sum(temp_bytes),sum(blks_read),sum(blks_hit) from pg_stat_database where datname=current_database()")
    print("QA database cumulative count/temp bytes/blocks read/hits",cur.fetchone())
with connection.cursor() as cur:
    for tbl in ("products_product","catalog_material"):
        for label,sql in [
             ("window","SELECT id, count(*) over() FROM "+tbl+" WHERE upper(name) LIKE '%999%' OR upper(code) LIKE '%999%' ORDER BY code,id LIMIT 25"),
             ("count","SELECT count(*) FROM "+tbl+" WHERE upper(name) LIKE '%999%' OR upper(code) LIKE '%999%'"),
             ("page","SELECT id FROM "+tbl+" WHERE upper(name) LIKE '%999%' OR upper(code) LIKE '%999%' ORDER BY code,id LIMIT 25"),
             ("offset","SELECT id FROM "+tbl+" WHERE upper(code) LIKE '%QA%' ORDER BY code,id OFFSET 3000 LIMIT 25"),
        ]:
            cur.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "+sql)
            p=cur.fetchone()[0][0]
            print("PAGE",tbl,label,p["Execution Time"],p["Plan"]["Shared Hit Blocks"],nodes(p["Plan"]))
        cur.execute("SELECT code,id FROM "+tbl+" WHERE upper(code) LIKE '%QA%' ORDER BY code,id OFFSET 2999 LIMIT 1")
        anchor=cur.fetchone()
        sql="SELECT id FROM "+tbl+" WHERE upper(code) LIKE '%%QA%%' AND (code,id)>(%s,%s) ORDER BY code,id LIMIT 25"
        cur.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "+sql,anchor)
        p=cur.fetchone()[0][0]
        print("PAGE",tbl,"seek",p["Execution Time"],p["Plan"]["Shared Hit Blocks"],nodes(p["Plan"]))
        cur.execute(sql,anchor);seek=cur.fetchall()
        cur.execute("SELECT id FROM "+tbl+" WHERE upper(code) LIKE '%QA%' ORDER BY code,id OFFSET 3000 LIMIT 25")
        assert seek==cur.fetchall() and len(seek)==25
```
