from django.db import migrations


TABLES = (
    "audit_auditlog",
    "stock_movements_stockmovement",
    "stock_movements_materialissuemovement",
    "stock_movements_issuelotallocation",
    "bmr_dispatchrecord",
    "bmr_dispatchline",
    "bmr_orderdispatchauditlog",
    "bmr_documentrevision",
)

FORWARD = """
CREATE FUNCTION cmhp_reject_history_mutation() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'Append-only history: % on %', TG_OP, TG_TABLE_NAME;
END;
$$ LANGUAGE plpgsql;
""" + "".join(
    f"CREATE TRIGGER cmhp_history_guard BEFORE UPDATE OR DELETE ON {table} "
    "FOR EACH ROW EXECUTE FUNCTION cmhp_reject_history_mutation();\n"
    for table in TABLES
)

REVERSE = "".join(
    f"DROP TRIGGER cmhp_history_guard ON {table};\n" for table in TABLES
) + "DROP FUNCTION cmhp_reject_history_mutation();"


class Migration(migrations.Migration):
    dependencies = [
        ("audit", "0002_auditlog_store"),
        ("stock_movements", "0007_alter_lotqualitystatus_status_issuelotallocation"),
        ("bmr", "0008_bmrdocument_version_orderdocumentrecord_version_and_more"),
    ]
    operations = [migrations.RunSQL(FORWARD, REVERSE)]
