from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.audit.models import AuditLog
from apps.companies.models import Company, CompanyMembership
from apps.customers.models import Customer
from apps.permissions.models import PermissionDefinition, UserPageAccess
from apps.permissions.page_registry import ALL_PAGE_KEYS, INVENTORY_PAGE_KEYS, ROLE_DEFAULTS, get_role_defaults
from apps.permissions.services import seed_user_page_access, user_has_page_access
from apps.products.models import Product
from apps.sales_orders.models import SalesOrder
from apps.stores.models import SharedStore, StoreMembership

User = get_user_model()


class PageAccessControlTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.company_a, _ = Company.objects.get_or_create(
            code="CMHP", defaults={"legal_name": "CMHP Pharma", "display_name": "CMHP Pharma"}
        )
        self.company_b, _ = Company.objects.get_or_create(
            code="TEJ", defaults={"legal_name": "Tej Biocare", "display_name": "Tej Biocare"}
        )
        # Deactivate any extra active stores seeded by migrations so single-store tests are deterministic
        SharedStore.objects.exclude(code="MAINWH").update(is_active=False)
        self.store, _ = SharedStore.objects.get_or_create(
            code="MAINWH", defaults={"name": "Main Warehouse", "is_active": True}
        )
        if not self.store.is_active:
            self.store.is_active = True
            self.store.save(update_fields=["is_active"])

        # Seed catalog permissions exercised by permission-code endpoints
        for code, module in (
            ("products.view", "products"),
            ("products.create", "products"),
            ("formulas.view", "formulas"),
            ("orders.view", "orders"),
            ("orders.create", "orders"),
            ("customers.view", "customers"),
            ("customers.create", "customers"),
        ):
            PermissionDefinition.objects.get_or_create(
                code=code,
                defaults={
                    "name": code,
                    "module": module,
                    "scope": PermissionDefinition.Scope.COMPANY,
                },
            )

        self.superuser = User.objects.create_superuser(
            username="super_admin",
            email="admin@cmhp.local",
            password="StrongPassword123!",
            role="ADMIN",
        )
        CompanyMembership.objects.create(user=self.superuser, company=self.company_a, is_active=True)
        CompanyMembership.objects.create(user=self.superuser, company=self.company_b, is_active=True)
        seed_user_page_access(self.superuser, role_code="ADMIN", actor=self.superuser)

        self.customer = Customer.objects.create(
            company=self.company_a,
            code="CUST-01",
            name="Apex Distributor",
            created_by=self.superuser,
        )
        self.order = SalesOrder.objects.create(
            company=self.company_a,
            reference="SO-TEST-1",
            customer=self.customer,
            order_date="2026-12-01",
            currency="INR",
            status="CONFIRMED",
            confirmed_at=timezone.now(),
            confirmed_by=self.superuser,
            created_by=self.superuser,
        )

    def _create_role_user(self, username, role_code, company):
        user = User.objects.create_user(
            username=username,
            email=f"{username}@cmhp.local",
            password="StrongPassword123!",
            role=role_code,
        )
        CompanyMembership.objects.create(user=user, company=company, is_active=True)
        seed_user_page_access(user, role_code=role_code, actor=self.superuser, sync_store=True)
        return user

    def test_registry_and_management_endpoints_are_superuser_only(self):
        gm = self._create_role_user("gm_test", "GENERAL_MANAGER", self.company_a)
        hr = self._create_role_user("hr_test", "HR", self.company_a)
        qc = self._create_role_user("qc_test", "QC", self.company_a)

        # Non-superusers (even GM and HR) get 403 on registry & user page-access
        for actor in (gm, hr, qc):
            self.client.force_authenticate(user=actor)
            res_reg = self.client.get("/api/v1/page-access/registry/")
            self.assertEqual(res_reg.status_code, 403, f"Registry leaked to {actor.role}")

            res_get = self.client.get(f"/api/v1/users/{qc.id}/page-access/")
            self.assertEqual(res_get.status_code, 403, f"GET user page access leaked to {actor.role}")

            res_put = self.client.put(
                f"/api/v1/users/{qc.id}/page-access/",
                {"pages": {"dispatch": "edit"}},
                format="json",
            )
            self.assertEqual(res_put.status_code, 403, f"PUT user page access allowed for {actor.role}")

        # Superuser succeeds
        self.client.force_authenticate(user=self.superuser)
        res_reg = self.client.get("/api/v1/page-access/registry/")
        self.assertEqual(res_reg.status_code, 200)
        returned_keys = {p["key"] for p in res_reg.data["pages"]}
        self.assertEqual(returned_keys, set(ALL_PAGE_KEYS))
        self.assertEqual(set(res_reg.data["role_defaults"].keys()), set(ROLE_DEFAULTS.keys()))

    def test_user_creation_via_api_seeds_role_defaults_and_role_update_preserves_ticks(self):
        self.client.force_authenticate(user=self.superuser)
        res_create = self.client.post(
            "/api/v1/users/",
            {
                "username": "prod_new",
                "email": "prod_new@cmhp.local",
                "first_name": "Prod",
                "last_name": "Officer",
                "initial_password": "StrongPassword123!",
                "role": "PRODUCTION",
            },
            format="json",
        )
        self.assertEqual(res_create.status_code, 201, res_create.data)
        uid = res_create.data["id"]

        created_user = User.objects.get(pk=uid)
        self.assertEqual(created_user.role, "PRODUCTION")
        self.assertTrue(created_user.page_access_configured)

        # Customize dispatch to edit
        res_put = self.client.put(
            f"/api/v1/users/{uid}/page-access/",
            {"pages": {"dispatch": "edit"}},
            format="json",
        )
        self.assertEqual(res_put.status_code, 200)
        self.assertEqual(res_put.data["pages"]["dispatch"], "edit")

        audit = AuditLog.objects.filter(
            action="user.page_access_updated",
            target_id=uid,
        ).order_by("-id").first()
        self.assertIsNotNone(audit)
        self.assertEqual(audit.before["dispatch"], "view")
        self.assertEqual(audit.after["dispatch"], "edit")

        # Change role from PRODUCTION -> QC via PATCH /users/{id}/: ticks must NOT reset!
        res_patch = self.client.patch(
            f"/api/v1/users/{uid}/",
            {"role": "QC"},
            format="json",
        )
        self.assertEqual(res_patch.status_code, 200)
        self.assertEqual(res_patch.data["role"], "QC")
        self.assertTrue(user_has_page_access(created_user, "production", edit=True))
        self.assertTrue(user_has_page_access(created_user, "dispatch", edit=True))
        self.assertFalse(user_has_page_access(created_user, "quality_control", edit=True))

    def test_validation_rejects_invalid_keys_and_levels(self):
        qc = self._create_role_user("qc_val", "QC", self.company_a)
        self.client.force_authenticate(user=self.superuser)

        bad_key = self.client.put(
            f"/api/v1/users/{qc.id}/page-access/",
            {"pages": {"nonexistent_page": "view"}},
            format="json",
        )
        self.assertEqual(bad_key.status_code, 400)

        bad_level = self.client.put(
            f"/api/v1/users/{qc.id}/page-access/",
            {"pages": {"dispatch": "admin"}},
            format="json",
        )
        self.assertEqual(bad_level.status_code, 400)

        # Model invariant: can_edit=True forces can_view=True
        entry = UserPageAccess.objects.create(
            user=qc,
            page_key="records",
            can_view=False,
            can_edit=True,
        ) if not UserPageAccess.objects.filter(user=qc, page_key="records").exists() else UserPageAccess.objects.get(user=qc, page_key="records")
        entry.can_view = False
        entry.can_edit = True
        entry.save()
        entry.refresh_from_db()
        self.assertTrue(entry.can_view)
        self.assertTrue(entry.can_edit)

    def test_all_seven_roles_default_enforcement_across_both_companies(self):
        for company in (self.company_a, self.company_b):
            for role_code in ("GENERAL_MANAGER", "STORE_MANAGER", "QA", "QC", "PRODUCTION", "HR"):
                uname = f"{role_code.lower()}_{company.code.lower()}"
                user = self._create_role_user(uname, role_code, company)
                self.client.force_authenticate(user=user)

                me = self.client.get("/api/v1/me/page-access/")
                self.assertEqual(me.status_code, 200)
                expected_defaults = get_role_defaults(role_code)
                for key, level in expected_defaults.items():
                    if level == "none":
                        self.assertNotIn(key, me.data["pages"])
                    else:
                        self.assertEqual(me.data["pages"][key], level)

                # Product API check (permission code based):
                prod_res = self.client.get(f"/api/v1/companies/{company.id}/products/")
                if expected_defaults["products"] == "none":
                    self.assertEqual(prod_res.status_code, 403, f"{uname} should NOT view products")
                else:
                    self.assertEqual(prod_res.status_code, 200, f"{uname} should view products")

                prod_post = self.client.post(
                    f"/api/v1/companies/{company.id}/products/",
                    {"code": f"P-{uname}", "name": "Prod"},
                    format="json",
                )
                if expected_defaults["products"] == "edit":
                    self.assertNotEqual(prod_post.status_code, 403, f"{uname} should be allowed to POST products")
                else:
                    self.assertEqual(prod_post.status_code, 403, f"{uname} should get 403 on POST products")

                # HRMS Employees check (PageAccessPermission):
                emp_res = self.client.get(f"/api/v1/companies/{company.id}/hrms/employees/")
                if expected_defaults["employees"] == "none":
                    self.assertEqual(emp_res.status_code, 403, f"{uname} should NOT view employees")
                else:
                    self.assertEqual(emp_res.status_code, 200, f"{uname} should view employees")

                # User Management check: GM & HR have Edit, others hidden (403)
                um_res = self.client.get("/api/v1/users/")
                if expected_defaults["user_management"] == "none":
                    self.assertEqual(um_res.status_code, 403)
                else:
                    self.assertEqual(um_res.status_code, 200)

    def test_dynamic_qc_dispatch_grant_and_revoke(self):
        qc = self._create_role_user("qc_disp", "QC", self.company_a)

        # Default QC has View only on dispatch -> GET 200, POST 403
        self.client.force_authenticate(user=qc)
        self.assertEqual(
            self.client.get(f"/api/v1/companies/{self.company_a.id}/dispatch/tracking/").status_code,
            200,
        )
        res_post = self.client.post(
            f"/api/v1/companies/{self.company_a.id}/orders/{self.order.id}/dispatch-confirm/",
            {},
            format="json",
        )
        self.assertEqual(res_post.status_code, 403)

        # Admin gives QC Edit on dispatch
        self.client.force_authenticate(user=self.superuser)
        res_grant = self.client.put(
            f"/api/v1/users/{qc.id}/page-access/",
            {"pages": {"dispatch": "edit"}},
            format="json",
        )
        self.assertEqual(res_grant.status_code, 200)

        # QC can now pass permission gate (returns 400 business validation, NOT 403)
        self.client.force_authenticate(user=qc)
        res_post_edit = self.client.post(
            f"/api/v1/companies/{self.company_a.id}/orders/{self.order.id}/dispatch-confirm/",
            {},
            format="json",
        )
        self.assertNotEqual(res_post_edit.status_code, 403)

        # Admin unticks dispatch -> both GET and POST return 403
        self.client.force_authenticate(user=self.superuser)
        self.client.put(
            f"/api/v1/users/{qc.id}/page-access/",
            {"pages": {"dispatch": "none"}},
            format="json",
        )
        self.client.force_authenticate(user=qc)
        self.assertEqual(
            self.client.get(f"/api/v1/companies/{self.company_a.id}/dispatch/tracking/").status_code,
            403,
        )
        self.assertEqual(
            self.client.post(
                f"/api/v1/companies/{self.company_a.id}/orders/{self.order.id}/dispatch-confirm/",
                {},
                format="json",
            ).status_code,
            403,
        )

    def test_inventory_store_membership_auto_sync_and_multi_store_selector(self):
        # HR by default has no inventory pages -> no active StoreMembership
        hr = self._create_role_user("hr_inv", "HR", self.company_a)
        self.assertFalse(StoreMembership.objects.filter(user=hr, is_active=True).exists())

        # Single store exists: ticking one inventory page auto-creates membership
        self.client.force_authenticate(user=self.superuser)
        res_on = self.client.put(
            f"/api/v1/users/{hr.id}/page-access/",
            {"pages": {"inventory_stock": "view"}},
            format="json",
        )
        self.assertEqual(res_on.status_code, 200)
        self.assertTrue(StoreMembership.objects.filter(user=hr, store=self.store, is_active=True).exists())

        # Unticking all inventory pages deactivates store membership
        clear_inv = {k: "none" for k in INVENTORY_PAGE_KEYS}
        res_off = self.client.put(
            f"/api/v1/users/{hr.id}/page-access/",
            {"pages": clear_inv},
            format="json",
        )
        self.assertEqual(res_off.status_code, 200)
        self.assertFalse(StoreMembership.objects.filter(user=hr, is_active=True).exists())

        # Multiple active stores: ticking without store_id raises 400; with store_id succeeds
        store_b = SharedStore.objects.create(code="SECWH", name="Secondary Warehouse")
        res_missing = self.client.put(
            f"/api/v1/users/{hr.id}/page-access/",
            {"pages": {"inventory_stock": "view"}},
            format="json",
        )
        self.assertEqual(res_missing.status_code, 400)

        res_selected = self.client.put(
            f"/api/v1/users/{hr.id}/page-access/",
            {"pages": {"inventory_stock": "view"}, "store_id": store_b.id},
            format="json",
        )
        self.assertEqual(res_selected.status_code, 200)
        self.assertTrue(StoreMembership.objects.filter(user=hr, store=store_b, is_active=True).exists())


    def test_permission_migration_preserves_legacy_members_and_flags(self):
        from django.apps import apps
        from django.db import connection
        from importlib import import_module
        migration = import_module("apps.permissions.migrations.0042_migrate_existing_users_page_access")
        models = [apps.get_model(name) for name in (
            "users.User", "permissions.UserPageAccess", "permissions.MembershipRole",
            "permissions.StoreRoleAssignment", "stores.StoreMembership", "companies.CompanyMembership",
        )]
        def snapshot():
            return [list(model.objects.order_by("pk").values()) for model in models]

        from apps.permissions.models import CompanyRole, MembershipRole
        scoped = User.objects.create_user(username="scoped-review", email="scoped@example.invalid")
        membership = CompanyMembership.objects.create(company=self.company_a, user=scoped)
        role, _ = CompanyRole.objects.get_or_create(company=self.company_a, code="SUPER_ADMIN",
                                                     defaults={"name": "Scoped administrator"})
        MembershipRole.objects.create(membership=membership, role=role)
        before = snapshot()
        migration.migrate_existing_users(apps, connection.schema_editor())
        self.assertEqual(snapshot(), before)
        scoped.refresh_from_db()
        self.assertFalse(scoped.is_superuser)
        self.assertFalse(scoped.page_access_configured)
        self.assertFalse(CompanyMembership.objects.filter(user=scoped, company=self.company_b).exists())
