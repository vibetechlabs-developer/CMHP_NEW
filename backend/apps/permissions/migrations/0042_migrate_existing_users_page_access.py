"""Preserve legacy scope until a reviewed, explicit per-user page assignment.

Mapped page defaults are global. A company role, even SUPER_ADMIN, is
not authority to activate global page grants or change store membership.
Existing installations that already ran the original migration must review
their grants against a pre-conversion snapshot. Do not guess former roles.
"""
from django.db import migrations


def migrate_existing_users(apps, schema_editor):
    # The new fields default to unconfigured. Do not convert any scoped
    # assignment, activate a membership, or grant a Django privilege.
    # Keep this named entry point for migration replay and regression tests.
    return None


class Migration(migrations.Migration):

    dependencies = [
        ("permissions", "0041_userpageaccess"),
        ("users", "0005_user_page_access_configured_user_role"),
        ("companies", "0001_initial"),
        ("stores", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(migrate_existing_users, migrations.RunPython.noop),
    ]
