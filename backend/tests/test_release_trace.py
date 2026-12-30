"""One synthetic order across purchasing, issue, quality, invoice and shipment."""
from decimal import Decimal
from uuid import uuid4

from django.test import TestCase
from rest_framework.test import APIClient

from apps.bmr.models import DispatchLine, OrderDocumentRecord
from apps.quality import batch_quality_services as quality
from apps.quality.finished_goods_views import serialize_stock
from apps.sales_orders.models import SalesOrderConfirmationPolicy
from apps.sales_orders.services import confirm_sales_order
from apps.stock_movements.models import IssueLotAllocation, ProductionCustody
from apps.stock_movements.services import post_material_issue, record_production_consumption
from tests import test_batch_quality as batches, test_material_issues as issues
from tests.test_dispatch_invoice import saved_invoice


class ReleaseTraceTests(TestCase):
    def test_receipt_to_customer(self):
        q = batches.BatchQualityTestCase()
        q.order_quantity = "50"
        q.setUp()
        reviewer = batches.make_user("sales")
        batches.grant(q.superuser, reviewer, q.company, "sales_orders.view", "sales_orders.confirm")
        SalesOrderConfirmationPolicy.objects.create(
            company=q.company, allow_self_confirmation=False, allow_zero_price_lines=False,
            allow_past_requested_delivery_dates=False, created_by=q.superuser, updated_by=q.superuser,
        )
        order = confirm_sales_order(actor=reviewer, company_id=q.company.pk,
                                    sales_order_id=q.order.pk, expected_version=q.order.version)
        warehouse = issues.MaterialIssueTestCase()
        warehouse.superuser, warehouse.company, warehouse.material = q.superuser, q.company, q.raw
        warehouse.client_ = issues.Client()
        warehouse.store = issues.SharedStore.objects.create(code="TRC", name="Trace store")
        warehouse.supplier = issues.Supplier.objects.create(code="TRCS", legal_name="Trace supplier")
        warehouse.user = batches.make_user("warehouse")
        issues.grant_company_permission(q.superuser, warehouse.user, q.company, "purchase_orders.view")
        issues.grant_store_permission(q.superuser, warehouse.user, warehouse.store, *issues.ISSUE_ALL_PERMS,
                                      *issues.RECEIVING_ALL_PERMS, "stock.view", "incoming_qc.decide")
        warehouse.token = issues.access_token_for(warehouse.user)
        warehouse._seed_recorded_receipt(Decimal("10"))
        warehouse._sales_order_id = order.pk
        draft = warehouse._create_issue("5", batch_plan_id=q.plan.pk, batch_reference=q.allocation.number,
                                        product_reference=q.product.name)
        self.assertEqual(draft.status_code, 201, draft.content)
        issue = post_material_issue(actor=warehouse.user, material_issue_id=draft.json()["id"],
                                    expected_version=draft.json()["version"])
        custody = ProductionCustody.objects.get(source_issue=issue)
        record_production_consumption(actor=warehouse.user, custody_id=custody.pk, quantity="5")
        custody.refresh_from_db()
        self.assertEqual(custody.consumed_quantity, Decimal("5"))

        client = APIClient()
        client.force_authenticate(q.superuser)
        base = f"/api/v1/companies/{q.company.pk}/"

        def post(path, data):
            response = client.post(base + path, data, format="json")
            self.assertIn(response.status_code, (200, 201), response.content)
            return response.json()

        post("bmr-documents/", {"orderId": str(order.pk), "batchNo": q.allocation.number,
                                "isDraft": False, "data": {"verified_packed_quantity": "50"}})
        post("production-statuses/", {"order_id": str(order.pk), "order_reference": order.reference,
                                      "production_status": "Completed", "packaging_status": "Completed",
                                      "bmr_status": "YES", "batch_no": q.allocation.number})
        case = quality.open_batch_quality_case(user=q.operator, company=q.company, batch_plan_id=q.plan.pk)

        def approve(fn, actor, **kwargs):
            return fn(user=actor, quality_case_id=case.pk, expected_version=case.version,
                      outcome="APPROVED", remarks="Synthetic review", **kwargs)[0]

        case = approve(quality.record_qc_decision, q.operator)
        case = approve(quality.record_qa_release, q.qa_signer)
        client.force_authenticate(q.qa_signer)
        post(f"production-statuses/{order.pk}/qa-release/", {"outcome": "RELEASED", "remarks": "Reviewed"})
        client.force_authenticate(q.superuser)
        case = approve(quality.record_coa_decision, q.operator, document_reference="TRACE-CERT")
        case = quality.mark_packaging_complete(user=q.operator, quality_case_id=case.pk, expected_version=case.version)
        case = approve(quality.record_packaging_decision, q.operator)
        stock = quality.post_finished_goods_stock(user=q.operator, company=q.company,
                                                  quality_case_id=case.pk, expected_version=case.version)
        client.force_authenticate(q.qa_signer)
        post(f"production-statuses/{order.pk}/qa-release/", {"outcome": "HOLD", "remarks": "Investigate"})
        client.force_authenticate(q.superuser)
        inventory = client.get(base + "finished-goods/")
        self.assertEqual(inventory.status_code, 200, inventory.content)
        self.assertEqual(Decimal(str(inventory.json()["results"][0]["availableBufferQty"])), 0)
        denied = client.post(base + f"finished-goods/{stock.pk}/allocations/",
                             {"orderRef": order.reference, "allocateQty": "50", "requestId": str(uuid4())},
                             format="json")
        self.assertEqual(denied.status_code, 400)
        self.assertFalse(stock.allocations.exists())
        client.force_authenticate(q.qa_signer)
        post(f"production-statuses/{order.pk}/qa-release/", {"outcome": "RELEASED", "remarks": "Disposition reviewed"})
        client.force_authenticate(q.superuser)
        post(f"finished-goods/{stock.pk}/allocations/", {"orderRef": order.reference, "allocateQty": "50",
                                                       "requestId": str(uuid4())})
        invoice = saved_invoice()
        invoice["sheetData"].update(company_name=q.company.legal_name, consignee_name=q.customer.name)
        invoice["sheetData"]["lines"][0].update(product_id=q.product.pk, description=q.product.name,
                                               qty="50", rate="20")
        invoice["total"] = 1060
        post(f"orders/{order.pk}/documents/", {"doc_type": "INVOICE", "data": invoice})
        post(f"orders/{order.pk}/dispatch-confirm/", {})
        post(f"orders/{order.pk}/dispatch-confirm/", {})
        shipment = DispatchLine.objects.get()
        self.assertEqual(shipment.allocation.sales_order_line.sales_order.customer_id, q.customer.pk)
        self.assertEqual(shipment.quantity, Decimal("50"))
        self.assertEqual(serialize_stock(shipment.allocation.stock)["availableBufferQty"], 0)
        self.assertEqual(OrderDocumentRecord.objects.get(doc_type="INVOICE").data["total"], 1060)
        split = IssueLotAllocation.objects.get(
            issue__source_material_issue__batch_plan=shipment.allocation.stock.batch_plan,
        )
        self.assertEqual(split.quantity, custody.consumed_quantity)
        self.assertEqual(split.receipt.lot_reference, "SYN-LOT")
        self.assertEqual(split.receipt.source_goods_receipt.source_purchase_order.supplier_id, warehouse.supplier.pk)
