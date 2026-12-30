from django.db import DatabaseError, transaction
from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.audit.models import AuditLog
from apps.audit.services import record
from apps.bmr.invoice_lifecycle import InvoiceLifecycleView
from apps.bmr.models import DocumentRevision, OrderDocumentRecord
from apps.companies.models import Company
from apps.users.models import User
from tests.test_dispatch_invoice import saved_invoice


class InvoiceManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.company = Company.objects.create(code="INVQA", legal_name="Invoice QA")
        cls.other = Company.objects.create(code="INVOTHER", legal_name="Other")
        cls.admin = User.objects.create_user(username="invoice-admin", is_superuser=True)
        cls.doc = OrderDocumentRecord.objects.create(company=cls.company, order_id="direct-invoice-1",
            doc_type="INVOICE", status="SAVED", data=saved_invoice())

    def request(self, method, body, company=None, user=None):
        req = getattr(APIRequestFactory(), method)("/", body, format="json")
        force_authenticate(req, user=user or self.admin)
        return InvoiceLifecycleView.as_view()(req, company_id=(company or self.company).pk,
                                              document_id=self.doc.pk)

    def test_edit_and_delete_keep_history(self):
        data = saved_invoice()
        data["sheetData"]["lines"][0]["qty"] = "20"
        data["total"] = 212
        response = self.request("patch", {"version": 1, "reason": "Quantity correction", "data": data})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(DocumentRevision.objects.filter(company=self.company, document_id=self.doc.pk).count(), 1)
        self.assertEqual(self.request("delete", {"version": 2, "reason": ""}).status_code, 400)
        self.assertEqual(self.request("delete", {"version": 2, "reason": "Duplicate"}).status_code, 200)
        self.doc.refresh_from_db()
        self.assertEqual(self.doc.status, "CANCELLED")
        self.assertEqual(set(AuditLog.objects.filter(company=self.company, target_type="invoice")
                             .values_list("action", flat=True)), {"invoice.edited", "invoice.deleted"})

    def test_claim_blocks_delete_and_cross_company_access(self):
        record(actor=self.admin, company=self.company, target_type="tally.sales.invoice",
               target_id=self.doc.pk, action="tally.claimed", after={"source": {"id": self.doc.pk}})
        self.assertEqual(self.request("delete", {"version": 1, "reason": "Duplicate"}).status_code, 403)
        self.assertEqual(self.request("delete", {"version": 1, "reason": "Duplicate"},
                                      company=self.other).status_code, 404)
        self.assertEqual(self.request("post", {"version": 1, "reason": "Review", "action": "correction"}).status_code, 201)

    def test_audit_is_append_only_on_postgresql(self):
        event = record(actor=self.admin, company=self.company, action="invoice.created",
                       target_type="invoice", target_id=self.doc.pk)
        with self.assertRaisesRegex(DatabaseError, "Append-only history"), transaction.atomic():
            AuditLog.objects.filter(pk=event.pk).update(action="changed")
        with self.assertRaisesRegex(DatabaseError, "Append-only history"), transaction.atomic():
            AuditLog.objects.filter(pk=event.pk).delete()
