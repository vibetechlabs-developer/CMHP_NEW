"""Regression for the pilot return disposition review."""
from django.core.exceptions import PermissionDenied
from django.test import TestCase
from rest_framework.test import APIClient

from apps.audit.models import AuditLog
from apps.stock_movements.models import IssueLotAllocation, LotQualityStatus, MaterialReturn, ProductionCustody
from apps.stock_movements.services import (
    decide_material_return_disposition, post_material_issue, record_unused_or_defective_return,
)
from tests import test_material_issues as issues


class ReturnReleaseTests(TestCase):
    def setUp(self):
        warehouse = self.warehouse = issues.MaterialIssueTestCase()
        warehouse.setUp()
        self.poster = issues.make_user("stock_poster")
        issues.grant_company_permission(warehouse.superuser, self.poster, warehouse.company, "purchase_orders.view")
        issues.grant_store_permission(warehouse.superuser, self.poster, warehouse.store,
                                      "stock_issue.view", "stock_issue.post", "receiving.view")
        self.api = APIClient()

    def receive_return(self):
        w = self.warehouse
        draft = w._create_issue("5").json()
        issue = post_material_issue(actor=w.user, material_issue_id=draft["id"], expected_version=draft["version"])
        custody = ProductionCustody.objects.get(source_issue=issue)
        record_unused_or_defective_return(actor=w.user, custody_id=custody.pk, quantity=1,
                                           return_type="UNUSED", reason="Unused at closure")
        self.item = MaterialReturn.objects.get()
        self.url = f"/api/v1/stores/{w.store.pk}/material-returns/{self.item.pk}/disposition/"

    def decide(self, user, reason):
        self.api.force_authenticate(user)
        return self.api.post(self.url, {"disposition": "RELEASED_USABLE", "reason": reason}, format="json")

    def test_stock_poster_cannot_release_and_qc_evidence_required(self):
        self.receive_return()
        self.assertEqual(self.decide(self.poster, "Reviewed").status_code, 403)
        with self.assertRaises(PermissionDenied):
            decide_material_return_disposition(actor=self.poster, return_id=self.item.pk,
                                               disposition="RELEASED_USABLE", reason="Reviewed")
        self.assertEqual(self.decide(self.warehouse.user, "  ").status_code, 400)
        self.item.refresh_from_db()
        self.assertEqual(self.item.disposition, "HELD_UNASSESSED")
        self.assertEqual(self.decide(self.warehouse.user, "Reinspection Q-7").status_code, 200)
        self.assertEqual(self.decide(self.warehouse.user, "Retry").status_code, 400)
        event = AuditLog.objects.get(action="material_return.disposition_decided", target_id=self.item.pk)
        self.assertEqual(event.after["receipt_id"], IssueLotAllocation.objects.get().receipt_id)
        self.assertEqual(event.after["reason"], "Reinspection Q-7")

    def test_held_lot_cannot_be_released_through_returns(self):
        self.receive_return()
        LotQualityStatus.objects.filter(stock_movement_id=IssueLotAllocation.objects.get().receipt_id).update(
            status="ON_HOLD")
        self.assertEqual(self.decide(self.warehouse.user, "Reviewed").status_code, 400)
        self.item.refresh_from_db()
        self.assertEqual(self.item.disposition, "HELD_UNASSESSED")

    def test_split_lots_require_separate_reconciliation(self):
        from decimal import Decimal
        self.warehouse._seed_recorded_receipt(Decimal("2"), suffix="B", days=15)
        self.receive_return()
        self.assertEqual(IssueLotAllocation.objects.count(), 2)
        self.assertEqual(self.decide(self.warehouse.user, "Reviewed").status_code, 400)
        self.item.refresh_from_db()
        self.assertEqual(self.item.disposition, "HELD_UNASSESSED")
