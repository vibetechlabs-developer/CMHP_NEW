from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("bmr", "0010_scannedbill")]
    operations = [migrations.AddField("tallymapping", "ledger_guids", models.JSONField(default=dict))]
