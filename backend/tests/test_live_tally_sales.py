from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.bmr import tally_sales as tally
from apps.bmr.tally_views import LiveTallySalesView, TallySalesView


class LiveSalesWorkspaceTests(SimpleTestCase):
    def request(self, method="get", data=None):
        factory = APIRequestFactory()
        request = getattr(factory, method)("/", data=data or {}, format="json")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True, pk=7))
        return LiveTallySalesView.as_view()(request, company_id=2)

    @patch.object(TallySalesView, "access")
    @patch.object(tally, "send")
    def test_unmapped_destination_does_not_connect_or_post(self, send, access):
        access.return_value = (SimpleNamespace(pk=2, code="CMHP"), {"company": "", "operators": [7]})
        self.assertEqual(self.request().data["category"], "COMPANY_NOT_CONFIGURED")
        self.assertEqual(self.request("post", {"action": "post", "id": 42}).status_code, 403)
        send.assert_not_called()

    @patch.object(TallySalesView, "access")
    @patch.object(tally, "check_company")
    def test_each_erp_company_uses_its_own_exact_live_destination(self, check, access):
        access.return_value = (SimpleNamespace(pk=3, code="TEJ"),
                               {"company": "TEJ BIOCARE", "operators": [7]})
        response = self.request()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["company"], "TEJ BIOCARE")
        self.assertTrue(response.data["ready"])
        check.assert_called_once_with("TEJ BIOCARE")

    @patch.object(tally, "send")
    def test_sample_requests_are_rejected(self, send):
        self.assertEqual(self.request("post", {"action": "preview", "sample": True}).status_code, 400)
        send.assert_not_called()

    @patch.object(TallySalesView, "access")
    @patch("apps.bmr.tally_views.events")
    @patch("apps.bmr.tally_views.invoice_source")
    @patch.object(tally, "send")
    def test_scan_status_requires_dispatch_and_never_writes(self, send, source, events, access):
        access.return_value = (SimpleNamespace(pk=2, code="CMHP"),
                               {"company": "CMHP PRIVATE LIMITED", "operators": [7]})
        events.return_value.order_by.return_value.first.return_value = None
        self.assertEqual(self.request(data={"invoice_id": 42}).data["status"], "pending")
        source.side_effect = tally.Blocked("No dispatch")
        self.assertEqual(self.request(data={"invoice_id": 42}).data["status"], "blocked")
        send.assert_not_called()

    @patch.object(TallySalesView, "access")
    @patch("apps.bmr.tally_views.events")
    @patch("apps.bmr.tally_views.invoice_source")
    def test_claims_require_reconciliation_and_posted_is_not_eligible(self, source, events, access):
        access.return_value = (SimpleNamespace(pk=2, code="CMHP"),
                               {"company": "CMHP PRIVATE LIMITED", "operators": [7]})
        last = events.return_value.order_by.return_value.first
        last.return_value = SimpleNamespace(action="tally.claimed")
        self.assertEqual(self.request(data={"invoice_id": 42}).data["status"], "failed")
        last.return_value = SimpleNamespace(action="tally.posted", after={"voucher": "17"})
        self.assertEqual(self.request(data={"invoice_id": 42}).data["voucher"], "17")
        source.assert_not_called()

    @patch.object(TallySalesView, "access")
    def test_operator_required_for_scan(self, access):
        access.return_value = (SimpleNamespace(pk=2), {"company": "CMHP PRIVATE LIMITED", "operators": []})
        self.assertEqual(self.request(data={"invoice_id": 42}).status_code, 403)
