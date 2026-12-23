# Architecture and dependencies

The workspace root is D:\CMHP_NEW at Git HEAD 505f560bff4361c6c331807d3cd923d3bb5f640b. The observed application is a modular monolith. React and Redux clients call Django REST Framework, which uses PostgreSQL with shared company and store references. Local settings enable debugging. WSGI and ASGI select production settings by default.

## Inventory

37 installed apps include 27 ERP apps. Current Python models include 107 custom and seven framework models. The 114 development tables reflect older migrations and intermediary relations. Equal totals do not imply schema parity. The 404 paths map to 273 distinct handler names.

The current frontend-junior tree has 22 feature directories, 43 explicit paths and 292 non-test JS/JSX files in the scan. One literal createSlice call and no literal createAsyncThunk calls were detected. Custom async logic can occur outside these patterns. The store subscribes to the ERP subtree and sends changed state to localStorage through src/store/store.js and src/store/persistence.js. Browser state should not substitute for server evidence. The Git frontend client had 15 features and 26 paths at discovery. Its 229 tracked files were absent during this review. No deployed client identity was assumed.

## Evidence files

- [Module counts and direct dependencies](MODULES.csv) cover all ERP apps.
- [Import evidence](IMPORTS.csv) contains 450 cross-app import occurrences with file and line. These are static Python imports excluding migrations and tests. Dynamic imports and string relationships require separate interpretation.
- [Model fields](MODEL_FIELDS.csv) includes type, target, nullability, decimal precision and on-delete policy. It describes the checkout.
- [Top-level symbols](SYMBOLS.csv) locates classes, serializers, services and functions.
- [Client inventory](CLIENT.csv) identifies route and Redux declarations.
- [Resolved endpoints](API_PATHS.csv) maps all URL patterns to handlers.

## Coupling

Sales orders depend on customer, quotation and product records. Batch planning depends on order lines and formula revisions. Manufacturing depends on allocated batch numbers and requisitions. Receiving writes inventory, which tracks material issues, production custody and returns. Quality and BMR each import the other. Quality cases and order-level production status independently store release indicators. Dispatch reads both, plus allocations and invoice JSON. These repeated sources of truth explain the inconsistent transitions in QA-01, QA-02 and COA-01.

Reciprocal imports also occur in purchasing/receiving and sales/batch planning. They establish coupling, not a runtime import error. No production scheduler, worker configuration or external accounting integration was verified.
