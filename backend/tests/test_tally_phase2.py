from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch
from xml.etree import ElementTree as ET

from concurrent.futures import ThreadPoolExecutor

from django.db import DatabaseError, connections, transaction
from django.test import SimpleTestCase, TestCase, TransactionTestCase, override_settings
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.audit.services import record
from apps.bmr import tally_policy as policy, tally_sales as t, tally_sync as sync
from apps.bmr.models import DispatchRecord, OrderDocumentRecord
from apps.bmr.scanned_invoices import accounting
from apps.bmr.tally_history import AdjustmentReview, History, describe
from apps.bmr.tally_views import TARGET
from apps.companies.models import Company
from apps.users.models import User
from tests import test_dispatch_invoice as dispatch
from tests.test_tally_sales import CONFIG, DATA


class GST(SimpleTestCase):
    def setUp(self):
        self.customer = SimpleNamespace(pk=5, name="Client", gst_number="")
        self.bill = t.invoice(DATA, "Client", CONFIG)
        self.sheet = deepcopy(DATA["sheetData"])
        self.sheet.update(company_gstin="24ABCDE1234F1Z6", supplier_code="24", consignee_code="24",
                          buyer_code="24", place_of_supply="Gujarat")
        self.sheet["lines"][0]["hsn"] = "3004"
        self.profile = {"approval": "TEST", "company": CONFIG["company"], "from": "2026-04-01",
            "through": "2027-03-31", "places": {"GUJARAT": "24"},
            "supplier": dict(state="24", gstin=self.sheet["company_gstin"], registration="regular"),
            "customers": {"5": dict(state="24", name="Client", registration="unregistered", gstin="",
                                    supply="domestic_goods", guid="party")},
            "hsn": {"3004": dict(rate=18, classification="taxable")},
            "ledgers": {k: dict(name=CONFIG[k], guid=k, classification="output_" + k)
                        for k in ("sales", "cgst", "sgst")}}

        self.profile["ledgers"]["sales"]["classification"] = "domestic_goods"

    def test_registered_customer(self):
        value = "27AAPFU0939F1ZV"
        policy.gstin(value, "27")
        self.profile["customers"]["5"].update(registration="regular", gstin=value)
        with self.assertRaises(t.Blocked):
            self.approve()

    def test_expired_and_missing(self):
        self.profile["through"] = "2026-03-31"
        with self.assertRaises(t.Blocked):
            self.approve()
        self.profile = {}
        with self.assertRaises(t.Blocked):
            self.approve()

    def approve(self):
        policy.approve(self.bill, self.sheet, self.profile, self.customer)

    def test_valid(self):
        self.approve()
        self.assertEqual(self.bill["masters"]["party"], "party")

    def test_checksum_state_format(self):
        for value in ("24ABCDE1234F1Z7", "24ABCDE1234F1X6", "99ABCDE1234F1Z6", "", "24A"):
            with self.subTest(value=value), self.assertRaises(t.Blocked):
                policy.gstin(value, "24")

    def test_supplier_registration(self):
        for kind in ("unregistered", "composition", "", "unknown"):
            self.profile["supplier"]["registration"] = kind
            with self.assertRaises(t.Blocked):
                self.approve()

    def test_registration_export_and_place(self):
        party = self.profile["customers"]["5"]
        for key, value in (("registration", "regular"), ("supply", "export"), ("supply", "SEZ"),
                           ("state", "27"), ("registration", "composition")):
            with self.subTest(key=key), self.assertRaises(t.Blocked):
                with patch.dict(party, {key: value}):
                    self.approve()
        self.sheet["place_of_supply"] = ""
        with self.assertRaises(t.Blocked):
            self.approve()

    def test_interstate(self):
        self.profile["customers"]["5"]["state"] = "27"
        self.profile["places"]["MAHARASHTRA"] = "27"
        self.sheet.update(buyer_code="27", consignee_code="27", place_of_supply="Maharashtra")
        with self.assertRaisesRegex(t.Blocked, "IGST"):
            self.approve()

    def test_rate_and_exemption(self):
        self.profile["hsn"]["3004"] = dict(rate=0, classification="exempt")
        with self.assertRaises(t.Blocked):
            self.approve()
        self.sheet["lines"][0].update(cgst_rate=0, sgst_rate=0)
        self.bill = t.invoice(dict(DATA, sheetData=self.sheet, total=100), "Client", CONFIG)
        self.approve()
        self.profile["hsn"]["3004"]["classification"] = "zero-rated"
        with self.assertRaises(t.Blocked):
            self.approve()

    def test_wrong_tax_mapping(self):
        self.profile["ledgers"]["cgst"]["classification"] = "output_sgst"
        with self.assertRaises(t.Blocked):
            self.approve()

    @patch.object(t, "find_existing", return_value=[])
    @patch.object(t, "collection")
    def test_live_identity(self, read, find):
        self.approve()
        rows = []
        for entry, group, tax in zip(self.bill["entries"],
                ["Sundry Debtors", "Sales Accounts", "Duties & Taxes", "Duties & Taxes"],
                ["", "", "Central Tax", "State Tax"]):
            # Tally.ERP 9 may return ledger/group/tax labels in a different case
            # from the ERP voucher fixture (for example "QA INPUT CGST").
            row = ET.Element("LEDGER", NAME=entry["ledger"].upper())
            for k, v in dict(PARENT=group.upper(), GUID=entry["role"], TAXTYPE="GST",
                             GSTTAXTYPE=tax.upper()).items():
                t.field(row, k, v)
            rows.append(row)
        read.side_effect = lambda kind, *a: rows if kind == "Ledger" else [ET.Element("COMPANY", NAME=CONFIG["company"])]
        t.preflight(self.bill)
        for key in ("GUID", "GSTTAXTYPE"):
            rows[-1].find(key).text = "changed"
            with self.assertRaises(t.Blocked):
                t.preflight(self.bill)
            rows[-1].find("GUID").text = "sgst"

    @patch.object(t, "HTTPConnection")
    def test_categories(self, conn):
        response = conn.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b"<"
        request = ET.fromstring("<ENVELOPE><HEADER><TALLYREQUEST>Export</TALLYREQUEST></HEADER><BODY/></ENVELOPE>")
        for exc, expected in [(None, "INVALID_XML"), (TimeoutError(), "CONNECTION_TIMEOUT"),
                              (ConnectionRefusedError(), "CONNECTION_FAILED")]:
            conn.return_value.request.side_effect = exc
            with self.assertRaises(t.Blocked) as error:
                t.send(request)
            self.assertEqual(error.exception.category, expected)
            if expected == "INVALID_XML":
                self.assertIn("line 1, column 0", str(error.exception))
                self.assertIn("unclosed token", str(error.exception))
        self.assertEqual(conn.call_args.kwargs["timeout"], 30)


class Lifecycle(TestCase):
    setUpTestData = classmethod(dispatch.DispatchInvoicePostgreSQLTests.setUpTestData.__func__)
    request = dispatch.DispatchInvoicePostgreSQLTests.request
    confirm = dispatch.DispatchInvoicePostgreSQLTests.confirm

    def setUp(self):
        self.assertEqual(self.confirm().status_code, 200)
        self.proof = policy.source(self.company, self.invoice.pk)[2]
        self.meta = dict(actor=self.actor, company=self.company, target_type=TARGET, target_id=self.invoice.pk)

    def test_dispatch_immutable(self):
        with self.assertRaisesRegex(DatabaseError, "Append-only history"), transaction.atomic():
            DispatchRecord.objects.filter(company=self.company).update(notes="changed")

    def test_cancel_before(self):
        OrderDocumentRecord.objects.filter(pk=self.invoice.pk).update(status="CANCELLED")
        with self.assertRaises(t.Blocked):
            policy.source(self.company, self.invoice.pk)

    @patch.object(t, "publish")
    def test_change_between_claim_and_publish(self, send):
        OrderDocumentRecord.objects.filter(pk=self.invoice.pk).update(status="CANCELLED")
        with self.assertRaises(t.Blocked):
            sync.publish(self.meta, {"source": self.proof}, "test")
        send.assert_not_called()

    @patch.object(t, "publish", return_value="1")
    def test_post_then_change(self, send):
        claim = record(**self.meta, action="tally.claimed", after={"source": self.proof})
        self.assertEqual(sync.publish(self.meta, {"source": self.proof}, "test"), "1")
        record(**self.meta, action="tally.posted", after={"voucher": "1"})
        self.assertEqual(describe(self.company, claim)["reconciliation"], "Matched")
        OrderDocumentRecord.objects.filter(pk=self.invoice.pk).update(data={})
        self.assertEqual(describe(self.company, claim)["reconciliation"], "Source changed")


class HistoryTests(TestCase):
    def setUp(self):
        self.company = Company.objects.create(code="H", legal_name="History")
        self.user = User.objects.create_user(username="admin1", email="history@qa.invalid", is_superuser=True)
        self.meta = dict(actor=self.user, company=self.company, target_type=TARGET)
        for i in range(21):
            self.claim = record(**self.meta, target_id=i+1, action="tally.claimed",
                after=dict(reference=f"QA-{i}", fy=2026, party="Demo", total="42", entries=["private"]))

    def call(self, view=History, user=None, **params):
        factory = APIRequestFactory()
        req = factory.get("/", params) if view == History else factory.post("/", params, format="json")
        force_authenticate(req, user=user or self.user)
        return view.as_view()(req, company_id=self.company.pk)

    def test_scope_and_pagination(self):
        other = Company.objects.create(code="OTHER", legal_name="Other")
        record(actor=self.user, company=other, target_type=TARGET, target_id=1,
               action="tally.claimed", after={"reference": "SECRET"})
        result = self.call(page=2, fy=2026, status="Unverified")
        self.assertEqual(result.data["count"], 21)
        self.assertEqual(len(result.data["results"]), 1)
        self.assertEqual(self.call(q="SECRET").data["count"], 0)
        self.assertNotIn("private", str(self.call(q="QA-20").data))
        self.assertEqual(self.call(kind="Purchase").data["count"], 0)

    def test_unauthorized(self):
        self.user.is_superuser = False
        self.assertEqual(self.call().status_code, 403)

    def test_review_requires_independence(self):
        params = dict(claim=self.claim.pk, ticket="FIN-42")
        self.assertEqual(self.call(AdjustmentReview, action="request", **params).status_code, 200)
        self.assertEqual(self.call(AdjustmentReview, action="approve", **params).status_code, 403)
        reviewer = User.objects.create_user(username="admin2", email="other@qa.invalid", is_superuser=True)
        self.assertEqual(self.call(AdjustmentReview, reviewer, action="approve", **params).status_code, 200)
        self.assertEqual(describe(self.company, self.claim)["status"], "Unverified")


class InFlight(TransactionTestCase):
    request = dispatch.DispatchInvoicePostgreSQLTests.request
    confirm = dispatch.DispatchInvoicePostgreSQLTests.confirm

    def test_invoice_locked_during_import(self):
        dispatch.DispatchInvoicePostgreSQLTests.setUpTestData.__func__(self)
        self.assertEqual(self.confirm().status_code, 200)
        proof = policy.source(self.company, self.invoice.pk)[2]
        meta = dict(actor=self.actor, company=self.company, target_type=TARGET, target_id=self.invoice.pk)
        record(**meta, action="tally.claimed", after={"source": proof})

        def contender():
            try:
                with transaction.atomic():
                    OrderDocumentRecord.objects.select_for_update(nowait=True).get(pk=self.invoice.pk)
            except DatabaseError as exc:
                return exc.__cause__.sqlstate
            finally:
                connections.close_all()

        def simulate_import(bill):
            with ThreadPoolExecutor(1) as pool:
                self.assertEqual(pool.submit(contender).result(timeout=10), "55P03")
            return "QA-1"

        with patch.object(t, "publish", side_effect=simulate_import):
            self.assertEqual(sync.publish(meta, {"source": proof}, "test"), "QA-1")
