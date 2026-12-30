# Database evidence appendix

These aggregate checks describe the development snapshot. They require no business row export. The audit used a read-only connection, a repeatable-read transaction and a ten-second statement timeout. The FK verification enumerated single-column constraints and counted unmatched non-null references with safely quoted identifiers. No updates were attempted.

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SET LOCAL statement_timeout = '10s';
SET LOCAL lock_timeout = '1s';

-- constraints
select contype,count(*),count(*) filter(where not convalidated) from pg_constraint where connamespace='public'::regnamespace group by 1;

-- indexes
select count(*),count(*) filter(where not indisvalid) from pg_index join pg_stat_user_tables on relid=indrelid;

-- fkindex
select count(*) from pg_constraint c where connamespace='public'::regnamespace and contype='f' and not exists(select 1 from pg_index i where i.indrelid=c.conrelid and i.indkey[0]=c.conkey[1] and i.indpred is null);

-- pkless
select count(*) from pg_stat_user_tables t where not exists(select from pg_constraint where conrelid=t.relid and contype='p');

-- schema
select column_name from information_schema.columns where table_name='users_user' and column_name in ('role','page_access_configured');

-- sizes
select relname,pg_relation_size(relid),pg_indexes_size(relid),pg_total_relation_size(relid) from pg_stat_user_tables where relname in ('stock_movements_materialissuemovement','catalog_material');

-- lot
select coalesce(l.status,'missing'),count(*) from stock_movements_stockmovement m left join stock_movements_lotqualitystatus l on l.stock_movement_id=m.id group by 1;

-- receipts
select r.status,count(*),count(m.id),count(*) filter(where m.quantity<>l.received_quantity or m.source_company_id<>r.company_id or m.material_id<>l.material_id or m.unit_id<>l.unit_id or m.source_goods_receipt_id<>r.id) from receiving_goodsreceiptline l join receiving_goodsreceipt r on r.id=l.goods_receipt_id left join stock_movements_stockmovement m on m.source_receipt_line_id=l.id group by 1;

-- issues
select i.status,count(*),count(m.id),count(*) filter(where m.quantity<>i.issued_quantity or m.source_company_id<>i.source_company_id or m.material_id<>i.material_id or m.unit_id<>i.unit_id) from stock_movements_materialissue i left join stock_movements_materialissuemovement m on m.source_material_issue_id=i.id group by 1;

-- balances
with a as (select store_id,source_company_id,material_id,unit_id,quantity q,case when l.status='APPROVED' then quantity else 0 end strictq from stock_movements_stockmovement m left join stock_movements_lotqualitystatus l on l.stock_movement_id=m.id union all select store_id,source_company_id,material_id,unit_id,-quantity,-quantity from stock_movements_materialissuemovement), b as(select sum(q) q,sum(strictq) s from a group by store_id,source_company_id,material_id,unit_id) select count(*),count(*) filter(where q<0),count(*) filter(where s<0) from b;

-- dispatch
select count(*),count(s.id),count(*) filter(where exists(select from bmr_orderdocumentrecord d where d.company_id=r.company_id and d.order_id=r.order_id)),count(*) filter(where exists(select from quality_finishedgoodsallocation a join sales_orders_salesorderline l on l.id=a.sales_order_line_id where l.sales_order_id=s.id)) from bmr_dispatchrecord r left join sales_orders_salesorder s on s.company_id=r.company_id and s.id::text=r.order_id;

-- duplicates
select count(*) from (select 1 from bmr_dispatchrecord group by company_id,order_id having count(*)>1)x;

-- trigger
select count(*) from pg_trigger where tgrelid in ('audit_auditlog'::regclass,'stock_movements_stockmovement'::regclass,'stock_movements_materialissuemovement'::regclass) and not tgisinternal;

-- rights
select has_table_privilege('audit_auditlog','UPDATE'),has_table_privilege('audit_auditlog','DELETE'),has_table_privilege('stock_movements_stockmovement','UPDATE');

-- code
select table_name,column_name from information_schema.columns where table_name in ('catalog_material','products_product','batch_plans_batchnumberallocation') and (column_name like '%code%' or column_name like '%number%');

-- Historical order-state reconciliation
SELECT s.status, s.workflow_stage, count(*)
FROM bmr_dispatchrecord d JOIN sales_orders_salesorder s
 ON s.company_id=d.company_id AND s.id::text=d.order_id
GROUP BY 1,2;

-- Project the pending role conversion without executing the migration
WITH roles AS (
 SELECT m.user_id,r.code FROM companies_companymembership m
 JOIN permissions_membershiprole a ON a.membership_id=m.id
 JOIN permissions_companyrole r ON a.role_id=r.id
 WHERE a.is_active AND m.is_active AND r.is_active
 UNION
 SELECT m.user_id,r.code FROM stores_storemembership m
 JOIN permissions_storeroleassignment a ON a.membership_id=m.id
 JOIN permissions_storerole r ON a.role_id=r.id
 WHERE a.is_active AND m.is_active AND r.is_active
)
SELECT count(*) FILTER (WHERE NOT u.is_superuser AND EXISTS
 (SELECT FROM roles WHERE user_id=u.id AND upper(trim(code))='SUPER_ADMIN')) AS promotions,
 count(*) FILTER (WHERE NOT u.is_superuser AND NOT EXISTS
 (SELECT FROM roles WHERE user_id=u.id AND upper(trim(code)) IN
 ('SUPER_ADMIN','MANAGEMENT','HR_ADMINISTRATOR','HR_MANAGER',
 'STORES_MANAGER','QA_ROLE','QC_ROLE','STORE_QC'))) AS fallback_users
FROM users_user u WHERE u.is_active;
ROLLBACK;
```

The balance calculation is specific to this snapshot with no material returns. A populated return ledger requires additional disposition logic. The header comparison is applicable here because material issue lines were empty. For multi-line issues reconcile by source_line, quantity and unit before rolling up.
