# Permission migration review

Read-only local development projection. Anonymous row numbers represent the sorted set of active accounts at inspection. No names, credentials or raw identifiers exported.

|Account|Companies|Stores|Distinct role codes|Existing global administrator|Former 0042 outcome|Revised 0042|
|---|---:|---:|---:|---|---|---|
|U1|2|1|3|Yes|ADMIN|Preserve 2 company and 1 store memberships, 3 role codes and current global flag|
|U2|1|0|0|Yes|ADMIN|Preserve 1 company and 0 store memberships, 0 role codes and current global flag|
|U3|1|0|0|Yes|ADMIN|Preserve 1 company and 0 store memberships, 0 role codes and current global flag|
|U4|2|1|1|No|STORE_MANAGER|Preserve 2 company and 1 store memberships, 1 role codes and current global flag|
|U5|1|1|3|No|fallback only|Preserve 1 company and 1 store memberships, 3 role codes and current global flag|
|U6|1|0|1|No|fallback only|Preserve 1 company and 0 store memberships, 1 role codes and current global flag|
|U7|1|0|1|No|fallback only|Preserve 1 company and 0 store memberships, 1 role codes and current global flag|
|U8|2|0|0|No|fallback only|Preserve 2 company and 0 store memberships, 0 role codes and current global flag|
|U9|1|0|0|No|fallback only|Preserve 1 company and 0 store memberships, 0 role codes and current global flag|
|U10|1|0|0|No|fallback only|Preserve 1 company and 0 store memberships, 0 role codes and current global flag|
|U11|1|0|0|No|fallback only|Preserve 1 company and 0 store memberships, 0 role codes and current global flag|
|U12|1|0|0|No|fallback only|Preserve 1 company and 0 store memberships, 0 role codes and current global flag|
|U13|0|0|0|No|fallback only|Preserve 0 company and 0 store memberships, 0 role codes and current global flag|

The old conversion would activate page permissions on all accounts, map nine to fallback and potentially deactivate memberships. The revised pending step performs no automatic grant or conversion. No page-dependent business access should be assumed until administrators complete a per-account entitlement review. Unconfigured users keep existing scoped permissions. Page-specific endpoints deny absent grants. No scoped role can grant global superuser status via this migration. Already-converted sites require a separate historical comparison.

Users 0005 follows users 0004 and adds blank role and unconfigured page defaults. Permissions 0041 follows 0040 and the user dependency and creates UserPageAccess. Permissions 0042 depends on 0041, users 0005, companies 0001 and stores 0001. HRMS 0002 follows HRMS 0001 and adds shift and related employee structures. Production and development were not migrated. Restore a matching backup rather than reversing populated schema additions.
