from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.bmr import tally_sales as tally
from apps.bmr.tally_views import TallySalesEligibilityView


class SalesEligibilityTests(SimpleTestCase):
    def request(self):
        request = APIRequestFactory().get("/")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True, pk=7))
        return TallySalesEligibilityView.as_view()(request, company_id=2, document_id=42)

    @patch.object(TallySalesEligibilityView, "access")
    @patch("apps.bmr.tally_views.events")
    @patch("apps.bmr.tally_views.invoice_source")
    @patch.object(tally, "send")
    def test_dispatch_evidence_required_without_tally_requests(self, send, source, events, access):
        access.return_value = (SimpleNamespace(pk=2), {"company": "CMHP PRIVATE LIMITED", "operators": [7]})
        events.return_value.order_by.return_value.first.return_value = None
        self.assertTrue(self.request().data["eligible"])
        source.side_effect = tally.Blocked("Dispatch eligibility changed.")
        result = self.request()
        self.assertFalse(result.data["eligible"])
        self.assertIn("confirmed dispatch", result.data["reason"])
        send.assert_not_called()

    @patch.object(TallySalesEligibilityView, "access")
    @patch("apps.bmr.tally_views.events")
    @patch("apps.bmr.tally_views.invoice_source")
    def test_existing_claim_blocks_eligibility(self, source, events, access):
        access.return_value = (SimpleNamespace(pk=2), {"company": "CMHP PRIVATE LIMITED", "operators": [7]})
        events.return_value.order_by.return_value.first.return_value = SimpleNamespace(action="tally.claimed")
        self.assertFalse(self.request().data["eligible"])
        source.assert_not_called()
