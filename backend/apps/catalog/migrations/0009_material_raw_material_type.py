from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("catalog", "0008_material_alcohol_percentage")]

    operations = [
        migrations.AddField(
            model_name="material",
            name="raw_material_type",
            field=models.CharField(
                blank=True,
                choices=[("CHEMICALS", "Chemicals"), ("HERBS_DRUGS", "Herbs/Drugs")],
                default="",
                max_length=20,
            ),
        ),
    ]
