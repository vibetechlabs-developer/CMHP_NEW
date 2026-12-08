from django.db import migrations

from apps.permissions.page_registry import INVENTORY_PAGE_KEYS, get_role_defaults


def migrate_existing_users(apps, schema_editor):
    User = apps.get_model("users", "User")
    MembershipRole = apps.get_model("permissions", "MembershipRole")
    StoreRoleAssignment = apps.get_model("permissions", "StoreRoleAssignment")
    UserPageAccess = apps.get_model("permissions", "UserPageAccess")
    SharedStore = apps.get_model("stores", "SharedStore")
    StoreMembership = apps.get_model("stores", "StoreMembership")

    active_stores = list(SharedStore.objects.filter(is_active=True))
    single_store = active_stores[0] if len(active_stores) == 1 else None

    for user in User.objects.all().iterator():
        company_codes = set(
            MembershipRole.objects.filter(
                membership__user=user,
                membership__is_active=True,
                is_active=True,
                role__is_active=True,
            ).values_list("role__code", flat=True)
        )
        store_codes = set(
            StoreRoleAssignment.objects.filter(
                membership__user=user,
                membership__is_active=True,
                is_active=True,
                role__is_active=True,
            ).values_list("role__code", flat=True)
        )
        codes = {c.strip().upper() for c in (company_codes | store_codes) if c}

        if user.is_superuser or "SUPER_ADMIN" in codes:
            new_role = "ADMIN"
            user.is_superuser = True
        elif "MANAGEMENT" in codes:
            new_role = "GENERAL_MANAGER"
        elif "HR_ADMINISTRATOR" in codes or "HR_MANAGER" in codes:
            new_role = "HR"
        elif "STORES_MANAGER" in codes:
            new_role = "STORE_MANAGER"
        elif "QA_ROLE" in codes:
            new_role = "QA"
        elif "QC_ROLE" in codes or "STORE_QC" in codes:
            new_role = "QC"
        else:
            new_role = ""

        defaults = get_role_defaults(new_role)
        for page_key, level in defaults.items():
            UserPageAccess.objects.update_or_create(
                user=user,
                page_key=page_key,
                defaults={
                    "can_view": level in ("view", "edit"),
                    "can_edit": level == "edit",
                },
            )

        has_inventory = any(defaults.get(k) in ("view", "edit") for k in INVENTORY_PAGE_KEYS)
        user.role = new_role
        user.page_access_configured = True
        user.common_inventory_access = has_inventory
        user.save(update_fields=["role", "is_superuser", "page_access_configured", "common_inventory_access"])

        if has_inventory:
            if single_store is not None:
                sm, created = StoreMembership.objects.get_or_create(
                    user=user, store=single_store, defaults={"is_active": True}
                )
                if not created and not sm.is_active:
                    sm.is_active = True
                    sm.save(update_fields=["is_active"])
        else:
            StoreMembership.objects.filter(user=user, is_active=True).update(is_active=False)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("permissions", "0041_userpageaccess"),
        ("users", "0005_user_page_access_configured_user_role"),
        ("companies", "0001_initial"),
        ("stores", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(migrate_existing_users, noop_reverse),
    ]
