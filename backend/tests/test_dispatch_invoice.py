from copy import deepcopy
from datetime import date
from uuid import uuid4

from django.db import transaction
from django.test import SimpleTestCase, TestCase
from django.urls import resolve
from django.utils import timezone
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.batch_plans.models import BatchPlan
from apps.bmr.dispatch_invoice import valid_dispatch_invoice
from apps.bmr.models import DispatchRecord, OrderDispatchAuditLog, OrderDocumentRecord, ProductionOrderStatus
from apps.catalog.models import UnitOfMeasure
from apps.companies.models import Company, CompanyMembership
from apps.customers.models import Customer
from apps.formulas.models import Formula, FormulaRevision
from apps.permissions.models import CompanyRole, MembershipRole, PermissionDefinition
from apps.products.models import Product
from apps.quality.models import BatchQualityCase, FinishedGoodsAllocation, FinishedGoodsStock
from apps.sales_orders.models import SalesOrder, SalesOrderLine
from apps.users.models import User


def saved_invoice():
    # The payload written by InvoiceViewPage: decimal strings are editable inputs.
    return {
        "invoice_no": "TEST-INVOICE",
        "total": 106,
        "sheetData": {
            "invoice_no": "TEST-INVOICE",
            "company_name": "Synthetic supplier",
            "invoice_date": "30.11.2026",
            "consignee_name": "Synthetic consignee",
            "postage_packing": "",
            "rounding_off_override": None,
            "lines": [{"description": "Synthetic product", "qty": "10", "rate": "10", "cgst_rate": "3", "sgst_rate": "3"}],
        },
    }


def editor_compatibility_invoices():
    for name, qty, rate, postage, total in (
        ("leading-dot quantity", ".5", "10", "", 5),
        ("two-stage postage rounding", "1", "1", "0.495", 2),
    ):
        data = saved_invoice()
        data["total"] = total
        data["sheetData"]["postage_packing"] = postage
        data["sheetData"]["lines"][0].update(qty=qty, rate=rate, cgst_rate="", sgst_rate="")
        yield name, data


def invalid_invoices():
    valid = saved_invoice()
    for name, sheet in (
        ("text sheet", "not a sheet"), ("numeric sheet", 123), ("boolean sheet", True),
        ("null sheet", None), ("empty string sheet", ""), ("empty array sheet", []),
        ("empty object sheet", {}), ("unrecognized structure", {"item": "value"}),
    ):
        yield name, {**valid, "sheetData": sheet}
    for field in ("invoice_no", "company_name", "invoice_date", "consignee_name", "lines"):
        data = deepcopy(valid)
        del data["sheetData"][field]
        yield f"missing sheet {field}", data
    for name, value in (
        ("different invoice number", {"invoice_no": "OTHER"}),
        ("invalid calendar date", {"invoice_date": "31.02.2026"}),
        ("placeholder consignee", {"consignee_name": "—"}),
        ("invalid line container", {"lines": {"description": "Synthetic"}}),
        ("invalid line item", {"lines": ["Synthetic"]}),
        ("invalid quantity", {"lines": [{"description": "Synthetic", "qty": True, "rate": 10}]}),
        ("partial line", {"lines": [{"description": "Synthetic", "qty": 10}]}),
        ("invalid tax", {"lines": [{"description": "Synthetic", "qty": 10, "rate": 10, "cgst_rate": -1}]}),
    ):
        yield name, {**valid, "sheetData": {**valid["sheetData"], **value}}
    data = saved_invoice()
    data["sheetData"]["lines"].append({"unexpected": "not an editable line"})
    yield "unknown line shape alongside a valid line", data
    for total in (-1, "NaN", True, 100, None):
        yield f"invalid total {total!r}", {**valid, "total": total}
    yield "missing envelope invoice number", {"total": valid["total"], "sheetData": valid["sheetData"]}
    yield "missing envelope total", {"invoice_no": valid["invoice_no"], "sheetData": valid["sheetData"]}


class DispatchInvoiceSchemaTests(SimpleTestCase):
    def test_editor_decimal_and_postage_compatibility(self):
        for name, data in editor_compatibility_invoices():
            with self.subTest(name=name):
                self.assertTrue(valid_dispatch_invoice(data))

    def test_rejects_invalid_numeric_strings(self):
        for value in (".", "..5", ".5x", "1e1", "0x10", "NaN", "Infinity", "1,000"):
            with self.subTest(value=value):
                data = saved_invoice()
                data["sheetData"]["lines"][0]["qty"] = value
                self.assertFalse(valid_dispatch_invoice(data))

    def test_valid_editor_sheet_and_optional_empty_row(self):
        data = saved_invoice()
        data["sheetData"]["lines"].append({"description": "", "qty": "", "rate": ""})
        self.assertTrue(valid_dispatch_invoice(data))

    def test_valid_numeric_production_sheet_uses_aggregate_rounding(self):
        data = saved_invoice()
        data["total"] = 1
        data["sheetData"]["lines"] = [
            {"description": "Synthetic product", "qty": 1, "rate": 0.248} for _ in range(6)
        ]
        self.assertTrue(valid_dispatch_invoice(data))

    def test_rejects_invalid_invoice_shapes_and_values(self):
        for name, data in invalid_invoices():
            with self.subTest(name=name):
                self.assertFalse(valid_dispatch_invoice(data))


class DispatchInvoicePostgreSQLTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        def fixture(model, **fields):
            return model.objects.bulk_create([model(**fields)])[0]

        cls.company = a = Company.objects.create(code="DIS12", legal_name="Synthetic supplier")
        cls.actor = actor = User.objects.create_user(username="dis12", email="dis12@audit.invalid")
        membership = CompanyMembership.objects.create(company=a, user=actor)
        role = CompanyRole.objects.create(company=a, code="DISPATCH", name="Dispatch")
        for code in ("bmr.view", "bmr.edit"):
            role.permissions.add(PermissionDefinition.objects.get_or_create(
                code=code, defaults={"name": code, "module": "bmr"},
            )[0])
        MembershipRole.objects.create(membership=membership, role=role)
        unit = fixture(UnitOfMeasure, code="DIS12-BTL", name="Bottle", dimension="COUNT")
        product = fixture(Product, company=a, code="P12", name="Synthetic product", sales_uom=unit, created_by=actor)
        customer = fixture(Customer, company=a, code="C12", name="Synthetic consignee", created_by=actor)
        cls.order = order = fixture(
            SalesOrder, company=a, reference="SO-DIS12", customer=customer, order_date=date(2026, 11, 30),
            currency="INR", status="CONFIRMED", workflow_stage="READY_TO_INVOICE", created_by=actor,
            confirmed_at=timezone.now(), confirmed_by=actor,
        )
        line = fixture(
            SalesOrderLine, sales_order=order, line_number=1, product=product, quantity=10,
            product_type_snapshot="Tablet", sales_uom_code_snapshot=unit.code, product_name_snapshot=product.name,
        )
        formula = fixture(Formula, company=a, product=product, code="F12", name="Synthetic formula", created_by=actor)
        revision = fixture(FormulaRevision, formula=formula, revision_number=1, base_output_quantity=1, output_uom=unit, created_by=actor)
        plan = fixture(
            BatchPlan, company=a, sales_order_line=line, formula_revision=revision, target_output_quantity=10,
            created_by=actor, source_line_number_snapshot=1, product_id_snapshot=product.pk,
            output_uom_id_snapshot=unit.pk, pack_uom_id_snapshot=unit.pk, formula_id_snapshot=formula.pk,
            formula_revision_number_snapshot=1, formula_base_output_quantity_snapshot=1,
        )
        case = fixture(
            BatchQualityCase, company=a, batch_plan=plan, batch_number_snapshot="B12",
            product_id_snapshot=product.pk, product_code_snapshot=product.code, product_name_snapshot=product.name,
            qc_status="APPROVED", qa_release_status="APPROVED", packaging_complete=True,
            packaging_qa_status="APPROVED", created_by=actor,
        )
        stock = fixture(
            FinishedGoodsStock, company=a, quality_case=case, batch_plan=plan, product=product,
            batch_number="B12", quantity=10, unit=unit, unit_code_snapshot=unit.code, posted_by=actor, posted_at=timezone.now(),
        )
        fixture(FinishedGoodsAllocation, stock=stock, sales_order_line=line, quantity=10, allocated_by=actor, request_id=uuid4())
        cls.production = fixture(
            ProductionOrderStatus, company=a, order_id=str(order.pk), order_reference=order.reference,
            production_status="Completed", packaging_status="Completed", qa_status="RELEASED", bmr_status="YES",
        )
        cls.invoice = fixture(
            OrderDocumentRecord, company=a, order_id=str(order.pk), doc_type="INVOICE", status="COMPLETED", data=saved_invoice(),
        )

    def request(self, method, suffix):
        path = f"/api/v1/companies/{self.company.pk}/" + suffix
        factory = APIRequestFactory()
        request = factory.get(path) if method == "get" else factory.post(
            path, {"invoice_data": saved_invoice()}, format="json",
        )
        force_authenticate(request, self.actor)
        match = resolve(path)
        return match.func(request, **match.kwargs)

    def tracking(self):
        response = self.request("get", "dispatch/tracking/")
        self.assertEqual(response.status_code, 200)
        return next(row for row in response.data["results"] if row["order_id"] == str(self.order.pk))

    def confirm(self):
        return self.request("post", f"orders/{self.order.pk}/dispatch-confirm/")

    def snapshot(self):
        return (
            SalesOrder.objects.values().get(pk=self.order.pk),
            ProductionOrderStatus.objects.values().get(pk=self.production.pk),
            list(OrderDocumentRecord.objects.filter(company=self.company).values()),
            DispatchRecord.objects.count(), OrderDispatchAuditLog.objects.count(),
        )

    def test_rejected_invoice_leaves_every_dispatch_record_unchanged(self):
        cases = [(name, data, "COMPLETED") for name, data in invalid_invoices()]
        cases.append(("pending valid sheet", saved_invoice(), "PENDING"))
        for name, data, status in cases:
            with self.subTest(name=name):
                OrderDocumentRecord.objects.filter(pk=self.invoice.pk).update(data=data, status=status)
                before = self.snapshot()
                tracking = self.tracking()
                response = self.confirm()
                self.assertFalse(tracking["can_confirm_dispatch"])
                self.assertEqual(response.status_code, 400)
                self.assertIn("Invoice", response.data["pending"])
                self.assertEqual(response.data["error"], tracking["blocking_stage"])
                self.assertIn("valid invoice details", response.data["error"])
                self.assertEqual(self.snapshot(), before)

    def test_valid_invoice_allows_dispatch_without_creating_or_editing_invoice(self):
        self.assert_saved_invoice_dispatches()

    def test_editor_compatibility_invoices_allow_dispatch(self):
        for name, data in editor_compatibility_invoices():
            with self.subTest(name=name), transaction.atomic():
                OrderDocumentRecord.objects.filter(pk=self.invoice.pk).update(data=data)
                self.assert_saved_invoice_dispatches()
                transaction.set_rollback(True)

    def assert_saved_invoice_dispatches(self):
        before = list(OrderDocumentRecord.objects.values())
        self.assertTrue(self.tracking()["can_confirm_dispatch"])
        self.assertEqual(self.confirm().status_code, 200)
        self.assertEqual(DispatchRecord.objects.filter(company=self.company, order_id=str(self.order.pk)).count(), 1)
        self.assertEqual(OrderDispatchAuditLog.objects.filter(company=self.company, order_id=str(self.order.pk)).count(), 1)
        self.assertEqual(list(OrderDocumentRecord.objects.values()), before)
