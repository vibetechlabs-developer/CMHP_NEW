# REST API audit

[API_PATHS.csv](API_PATHS.csv) enumerates 404 patterns, including 368 versioned and 36 other paths. There are 273 qualified handler names and 144 registrations in BMR. Method names represent declared handlers. Permission and pagination columns are class metadata. Dynamic get_permissions, branch checks and manual pagination are not captured by these columns.

|Route or handler|Observation|
|---|---|
|POST /api/v1/stores/{store}/stock-movements/{movement}/quality-status/|Viewer obtained HTTP 200 for APPROVED. INV-01.|
|POST /api/v1/companies/{company}/production-statuses/{order}/qa-release/|Empty decision produced RELEASED. QA-01.|
|BatchQualityQaReleaseView.post|Calls the separate batch service with latest QC prerequisite.|
|COADocumentApproveView.post|Checks permission but delegates to a service with different prerequisites. COA-01.|
|OrderDocumentSaveView.post|Locked invoice overwritten, HTTP 200. FIN-02.|
|POST /api/v1/companies/{company}/orders/{order}/dispatch-confirm/|Ten successes created ten records. DSP-01.|
|DispatchTrackingListView.get|Reads order history before filtering. PERF-02.|
|ProductListCreateView and MaterialListCreateView|Bounded pages and search supported. See performance results.|

The available DispatchPage.jsx reads /dispatch/tracking/ near line 79 and posts to a company-scoped confirmation near line 231. The shared BMR URL module is included at /api/, /api/v1/, /api/v1/bmr/ and /api/v1/companies/. The shared callback is evidence against assuming an alias automatically bypasses authentication. Test every tenant and authorization variant before retiring a path.

Five class-level AllowAny handlers resolve to health, CSRF bootstrap, login, token refresh and logout. The authentication handlers include additional controls. No anonymous write conclusion follows from class metadata. The audit did not send requests to every route, crawl deployed APIs or establish unused endpoint status.
