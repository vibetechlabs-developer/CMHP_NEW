# Security and permission review

**Highest risk** — INV-01 was reproduced with a synthetic non-administrator. The view required active store membership, stock.view and company receipt visibility. Neither a specific incoming decision grant nor a completed inspection was needed for the legacy test account. A configured user must pass a page check, but inventory_stock edit also qualifies in source. Test both paths after a fix.

## Other evidence

- SEC-01 projects nine of 13 active users onto fallback page defaults after the pending migration. No non-superuser in this snapshot matched the promotion branch. The role mapping imports live page_registry logic. Require a frozen reviewed mapping.
- QA-03 confirms same-actor decisions when a synthetic account holds both permissions. This is a separation-of-duties risk. It is not proof of production assignments.
- SEC-02 covers tracked archives. No archive payload, secret, customer name, employee detail or JWT was included in this report.
- SEC-03 distinguishes application immutability from database role privileges. The batch quality decision trigger is enabled in development. Audit and the two movement tables have no corresponding noninternal trigger.
- SEC-04 concerns defaults only. The actual production identity provider, TLS termination, backup ACLs and edge policies were unavailable.

## Controls observed

backend/apps/authentication/views.py LoginView uses LoginRateThrottle and calls enforce_csrf. RefreshView and LogoutView also call enforce_csrf. Local DEBUG is on and production DEBUG is off. Authentication, company permission, store permission and page-access suites passed in model-only QA. Cross-company assertions in batch quality tests passed. These checks do not cover every API or deployment.

The available client's store subscribes to state.erp and writes a JSON snapshot to localStorage. Review the exact persisted field list and shared workstation retention before go-live. No sensitive value was collected. The audit used defensive source and permission review with synthetic fixtures only.
