from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("receiving", "0005_manual_entry_mode")]

    operations = [
        migrations.AddField(
            model_name="goodsreceiptline",
            name="ar_no",
            field=models.CharField(blank=True, default="", max_length=100),
        ),
    ]
