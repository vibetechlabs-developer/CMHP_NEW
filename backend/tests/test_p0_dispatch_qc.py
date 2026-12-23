from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import SimpleTestCase, TestCase
from django.urls import resolve
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.bmr.views import DispatchTrackingListView, _dispatch_bulk_slips, _dispatch_invoices


class DispatchReadinessTests(TestCase):
    def setUp(self):
        self.views = DispatchTrackingListView()
        self.line = SimpleNamespace(pk=7, quantity=10, product_type_snapshot="Tablet")
        self.order = SimpleNamespace(pk=11, reference="SO-11", status="CONFIRMED", lines=Mock())
        self.order.lines.all.return_value = [self.line]
        self.production = SimpleNamespace(
            qa_status="RELEASED", bmr_status="YES", production_status="Completed",
            packaging_status="Completed", coa_returned=False,
        )
        self.quality = dict(
            qc_status="APPROVED", qa_release_status="APPROVED",
            packaging_complete=True, packaging_qa_status="APPROVED", coa_status="APPROVED", coa_document_reference="CERT",
        )

    def readiness(self, *, invoice=True, quality=None, allocations=None):
        return self.views._compute_stages(
            self.order, self.production, invoice, [], None,
            [self.quality] if quality is None else quality,
            {7: 10} if allocations is None else allocations,
        )

    def test_all_independent_prerequisites_enable_dispatch(self):
        stages, completed, blocking = self.readiness()
        self.assertEqual(completed, len(stages))
        self.assertEqual(blocking, "")

    def test_draft_order_keeps_all_later_stages_pending_even_with_saved_progress(self):
        self.order.status = "DRAFT"
        stages, completed, blocking = self.readiness()

        self.assertEqual(stages[0]["key"], "order_created")
        self.assertEqual(stages[0]["status"], "yellow")
        self.assertTrue(all(stage["status"] == "white" for stage in stages[1:]))
        self.assertEqual(completed, 0)
        self.assertIn("Confirm the sales order", blocking)

        self.order.status = "CONFIRMED"
        stages, completed, blocking = self.readiness()
        self.assertEqual(completed, len(stages))
        self.assertEqual(blocking, "")

    def test_invoice_cannot_complete_other_stages(self):
        self.production.production_status = "In Progress"
        self.production.coa_returned = True
        quality = {**self.quality, "qa_release_status": "PENDING", "packaging_complete": False}
        stages, _, blocking = self.readiness(quality=[quality], allocations={7: 9})
        states = {stage["key"]: stage["status"] for stage in stages}
        self.assertEqual(states["invoice"], "green")
        for stage in ("qa", "production", "qc", "packaging", "stock"):
            self.assertNotEqual(states[stage], "green")
        self.assertIn("Allocated Stock", blocking)

    def test_stock_must_cover_each_line_not_just_order_total(self):
        self.order.lines.all.return_value.append(
            SimpleNamespace(pk=8, quantity=2, product_type_snapshot="Tablet")
        )
        self.assertIn("Allocated Stock", self.readiness(allocations={7: 12})[2])

    def test_legacy_qa_release_is_not_qc_approval(self):
        self.assertIn("QC pending", self.readiness(quality=[])[2])

    def test_completed_legacy_bulk_slip_uses_saved_form_and_latest_status(self):
        latest = SimpleNamespace(status="COMPLETED", has_payload=False)
        saved = SimpleNamespace(status="SAVED", has_payload=True)
        def blocking():
            return self.views._compute_stages(self.order, self.production, True, [latest, saved], None, [], {7: 10})[2]
        self.assertEqual(blocking(), "")
        latest.status = "PENDING"
        self.assertIn("QC pending", blocking())

    def test_invoice_and_slip_query_contracts(self):
        _, params = _dispatch_invoices().query.sql_with_params()
        self.assertIn("COMPLETED", params)
        self.assertIn("invoice_no", params)
        self.assertIn("sheetData", params)
        sql, _ = _dispatch_bulk_slips().query.sql_with_params()
        self.assertIn("has_payload", sql)
        self.assertIn("ORDER BY", sql)

    def test_confirmation_does_not_create_an_invoice_when_prerequisites_fail(self):
        path = "/api/v1/companies/2/orders/11/dispatch-confirm/"
        resolver = resolve(path)
        request = APIRequestFactory().post(path, {"invoice_data": {"test": True}}, format="json")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        with (
            patch("apps.bmr.views._get_company_for_action_any"),
            patch("apps.bmr.views.get_object_or_404", return_value=self.order),
            patch("apps.bmr.views.SalesOrder.objects") as orders,
            patch("apps.bmr.views.ProductionOrderStatus.objects") as production,
            patch("apps.bmr.views._dispatch_bulk_slips") as slips,
            patch("apps.bmr.views.BMRDocument.objects"),
            patch("apps.bmr.views.OrderDocumentRecord.objects.create") as save_invoice,
            patch("apps.bmr.views.DispatchRecord.objects.filter") as dispatch_lookup,
            patch("apps.bmr.views.DispatchRecord.objects.create") as save_dispatch,
            patch("apps.bmr.views._dispatch_invoices") as invoices,
            patch("apps.bmr.views._dispatch_stock", return_value=({}, {})),
            patch("apps.bmr.views._dispatch_quality_cases", return_value={}),
        ):
            dispatch_lookup.return_value.first.return_value = None
            self.order.workflow_stage = "READY_TO_INVOICE"
            orders.select_for_update.return_value.get.return_value = self.order
            production.select_for_update.return_value.filter.return_value.first.return_value = None
            production.filter.return_value.first.return_value = None
            invoices.return_value.select_for_update.return_value.filter.return_value.values_list.return_value.iterator.return_value = iter([])
            slips.return_value.filter.return_value = []
            response = resolver.func(request, **resolver.kwargs)
        self.assertEqual(response.status_code, 400)
        self.assertIn("Invoice", response.data["pending"])
        save_invoice.assert_not_called()
        save_dispatch.assert_not_called()

    def test_archiving_does_not_create_production_or_packaging_completion(self):
        path = "/api/v1/companies/2/orders/11/send-to-records/"
        request = APIRequestFactory().post(path, {}, format="json")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        match = resolve(path)
        self.production.production_status = "In Progress"
        self.production.packaging_status = "Pending"
        self.production.in_records = False
        self.production.dispatch_status = "NO"
        self.production.save = Mock()
        with (
            patch("apps.bmr.views._get_company_for_action_any"),
            patch("apps.bmr.views.ProductionOrderStatus.objects") as production,
            patch("apps.bmr.views.SalesOrder.objects") as orders,
        ):
            production.filter.return_value.first.return_value = self.production
            orders.filter.return_value.prefetch_related.return_value.first.return_value = None
            self.production.order_reference = ""
            response = match.func(request, **match.kwargs)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["pending"], ["Production not completed", "Packaging not completed"])
        self.production.save.assert_not_called()


class QcSlipAuthorizationTests(SimpleTestCase):
    def call(self, method, path, memberships, codes, payload=None):
        factory = APIRequestFactory()
        request = factory.get(path) if method == "get" else factory.post(path, payload or {}, format="json")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        match = resolve(path)
        with (
            patch("apps.quality.qc_slip_views.active_companies_for_user", return_value=memberships),
            patch("apps.quality.qc_slip_views.effective_permission_codes", return_value=codes),
        ):
            return match.func(request, **match.kwargs)

    def test_every_explicit_alias_rejects_a_nonmember_before_accessing_slips(self):
        memberships = Mock()
        memberships.filter.return_value.first.return_value = None
        for prefix in ("/api/v1/companies", "/api/v1/qc"):
            for method, suffix in (("get", ""), ("post", ""), ("post", "11/status/")):
                with self.subTest(prefix=prefix, method=method, suffix=suffix):
                    response = self.call(method, f"{prefix}/3/qc-slips/{suffix}", memberships, {"batch_quality.view", "batch_quality.qc_decide"})
                    self.assertEqual(response.status_code, 404)

    def test_implicit_company_requires_unambiguous_membership(self):
        for prefix in ("/api/v1/companies", "/api/v1/qc"):
            for memberships, expected in (([], 404), ([object(), object()], 400)):
                for method, suffix in (("get", ""), ("post", ""), ("post", "11/status/")):
                    response = self.call(method, f"{prefix}/slips/{suffix}", memberships, {"batch_quality.view"})
                    self.assertEqual(response.status_code, expected)

    def test_view_permission_does_not_allow_save_or_status_changes(self):
        for prefix in ("/api/v1/companies", "/api/v1/qc"):
            for suffix in ("", "11/status/"):
                self.assertEqual(self.call("post", f"{prefix}/slips/{suffix}", [object()], {"batch_quality.view"}).status_code, 403)

    def test_authorized_read_filters_records_to_the_resolved_company(self):
        company = SimpleNamespace(pk=2)
        memberships = Mock()
        memberships.filter.return_value.first.return_value = company
        with patch("apps.quality.qc_slip_views.QcSlipRecord.objects") as slips:
            response = self.call("get", "/api/v1/companies/2/qc-slips/", memberships, {"batch_quality.view"})
            slips.filter.assert_called_once_with(company=company)
        self.assertEqual(response.status_code, 200)

    def test_authorized_draft_save_and_completion_keep_working(self):
        company = SimpleNamespace(pk=2)
        codes = {"batch_quality.view", "batch_quality.qc_decide"}
        with (
            patch("apps.bmr.models.ProductionOrderStatus.objects") as production,
            patch("apps.quality.qc_slip_views.QcSlipRecord.objects") as slips,
            patch("apps.quality.qc_slip_views.QcSlipRecordSerializer") as serializer,
        ):
            production.filter.return_value.first.return_value = None
            serializer.return_value.data = {}
            slips.update_or_create.return_value = (SimpleNamespace(status="COMPLETED", completed_at=None), True)
            common = {"order_id": "11", "slip_kind": "bulk_release"}
            saved = self.call("post", "/api/v1/qc/slips/", [company], codes, {**common, "data": {"batch": "TEST"}})
            completed = self.call("post", "/api/v1/qc/slips/11/status/", [company], codes, common)
        self.assertEqual(saved.status_code, 201)
        self.assertEqual(completed.status_code, 200)
        self.assertEqual([call.kwargs["company"] for call in slips.update_or_create.call_args_list], [company, company])
