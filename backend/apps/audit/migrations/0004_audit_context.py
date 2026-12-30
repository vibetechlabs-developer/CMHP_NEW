from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("audit", "0003_protect_ledger_history")]
    operations = [
        migrations.AddField("auditlog", "username_snapshot", models.CharField(max_length=255, blank=True, default="")),
        migrations.AddField("auditlog", "module", models.CharField(max_length=50, blank=True, default="")),
        migrations.AddField("auditlog", "ip_address", models.GenericIPAddressField(null=True, blank=True)),
        migrations.AddField("auditlog", "reason", models.TextField(blank=True, default="")),
        migrations.AddField("auditlog", "outcome", models.CharField(max_length=16, default="unknown"),
                            preserve_default=False),
        migrations.AlterField("auditlog", "outcome", models.CharField(max_length=16, default="success")),
    ]
