from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("bmr", "0008_bmrdocument_version_orderdocumentrecord_version_and_more"),
    ]
    operations = [
        migrations.CreateModel(
            name="TallyMapping",
            fields=[
                ("company", models.OneToOneField(on_delete=models.PROTECT, primary_key=True,
                                                  serialize=False, to="companies.company")),
                ("destination", models.CharField(max_length=255, unique=True)),
                ("ledgers", models.JSONField(default=dict)),
                ("operators", models.JSONField(default=list)),
                ("version", models.PositiveIntegerField(default=1)),
            ],
        ),
    ]
