from unittest.mock import patch
from xml.etree import ElementTree as ET

from django.test import TestCase, override_settings
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.bmr import invoice_ocr, tally_sales as tally
from apps.bmr.models import ScannedBill, TallyMapping
from apps.bmr.scanned_invoices import ScanView, validate
from apps.companies.models import Company
from apps.users.models import User


@override_settings(DEBUG=True, TALLY_LOCAL_SAMPLE=True, TALLY_PURCHASE_USERS={})
class ScannerFlow(TestCase):
    def setUp(self):
        self.company = Company.objects.create(code="SCANQA", legal_name="Scanner QA")
        self.actor = User.objects.create_user(username="operator", email="qa@scanner.invalid", is_superuser=True)
        self.mapping = TallyMapping.objects.create(company=self.company, destination="CMHP PHARMA TEST",
            operators=[self.actor.pk], ledgers={"purchase": "Purchase Account", "sales": "Sales Account"})
        self.data = {"kind": "Purchase", "party": "ABC Pharma", "date": "2026-04-01",
            "number": "INV-101", "tax": "None", "total": "5000",
            "items": [{"name": "TEST PRODUCT 001", "qty": "100", "rate": "50", "disc": "0", "gst": "0"}]}

    @patch.object(tally, "send")
    def test_odd_paisa_saved_without_changing_original_or_posting(self, send):
        rows = [dict(self.data["items"][0], qty=str(q), rate=str(r), gst=str(g))
                for q, r, g in [(2,20,5), (1,85,5), (2,18,5), (1,120,12), (3,22,5)]]
        self.data.update(items=rows, total="372.75", tax="Local", date="2026-12-15")
        draft = self.draft()
        saved = ScannedBill.objects.get().data
        self.assertEqual((saved["taxable"], saved["tax_total"], saved["total"]), ("347.00", "25.75", "372.75"))
        self.assertEqual(saved["date"], "2026-12-15")
        self.assertEqual(self.call("preview", **draft).status_code, 409)
        send.assert_not_called()

    def call(self, action, **values):
        request = APIRequestFactory().post("/", {"action": action, **values}, format="json")
        force_authenticate(request, user=self.actor)
        return ScanView.as_view()(request, company_id=self.company.pk)

    def draft(self):
        row = self.call("save", bill=self.data)
        self.assertEqual(row.status_code, 200, row.data)
        return {"id": row.data["id"], "version": row.data["version"]}

    @override_settings(TALLY_SALES={"OTHER": {"company": "CMHP PHARMA TEST"}})
    def test_duplicate_destination(self):
        Company.objects.create(code="OTHER", legal_name="Other QA")
        self.assertEqual(self.call("preview", id=1, version=1).status_code, 403)

    def test_edit_and_duplicate(self):
        draft = self.draft()
        self.assertEqual(self.call("save", bill=self.data).status_code, 409)
        self.assertEqual(self.call("save", **draft, bill=self.data).data["version"], 2)
        self.assertEqual(self.call("save", **draft, bill=self.data).status_code, 409)

    @patch.object(tally, "preflight")
    def test_live_scanned_sale_needs_no_dispatch_record(self, preflight):
        self.data.update(kind="Sales")
        doc = self.draft()
        with self.settings(DEBUG=False):
            response = self.call("preview", **doc)
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["bill"]["kind"], "Sales")
        self.assertEqual(response.data["bill"]["party"], "ABC Pharma")
        preflight.assert_called_once()

    @patch.object(tally, "preflight")
    def test_live_scanned_purchase_uses_mapped_operator_and_needs_no_po_or_grn(self, preflight):
        doc = self.draft()
        with self.settings(DEBUG=False):
            response = self.call("preview", **doc)
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["bill"]["kind"], "Purchase")
        self.assertEqual(response.data["bill"]["party"], "ABC Pharma")
        preflight.assert_called_once()

    def test_tax(self):
        row = dict(self.data["items"][0], gst="18", disc="10")
        data, _ = validate(dict(self.data, items=[row, row], total="10620", tax="Local"))
        self.assertEqual(data["tax_part"], "810.00")
        with self.assertRaises(ValueError):
            validate(dict(self.data, total="12"))

    def test_scanner_save_reports_calculated_total_mismatch(self):
        response = self.call("save", bill=dict(self.data, total="5001"))
        self.assertEqual(response.status_code, 400)
        self.assertIn("Calculated total ₹5000.00 does not match", response.data["detail"])

    @patch.object(invoice_ocr, "scan", side_effect=ValueError(
        "Install invoice OCR dependencies on this server (missing: rapidocr_onnxruntime)"))
    def test_scan_shows_specific_ocr_server_error(self, scan):
        from django.core.files.uploadedfile import SimpleUploadedFile
        request = APIRequestFactory().post("/", {
            "action": "scan", "file": SimpleUploadedFile("bill.png", b"image", content_type="image/png")
        }, format="multipart")
        force_authenticate(request, user=self.actor)
        response = ScanView.as_view()(request, company_id=self.company.pk)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["detail"], str(scan.side_effect))

    @patch.object(tally, "send")
    def test_purchase_to_mock_tally(self, send):
        imports = []
        def reply(request):
            if request.findtext("./HEADER/TALLYREQUEST") == "Import Data":
                imports.append(request)
                return ET.fromstring("<R><CREATED>1</CREATED><ERRORS>0</ERRORS></R>")
            kind = request.findtext(".//COLLECTION/TYPE")
            rows = {
                "Company": '<COMPANY NAME="CMHP PHARMA TEST"/>',
                "Ledger": '<LEDGER NAME="ABC Pharma"><PARENT>Sundry Creditors</PARENT></LEDGER>'
                          '<LEDGER NAME="Purchase Account"><PARENT>Purchase Accounts</PARENT></LEDGER>',
                "Voucher": ("<V><VOUCHERTYPENAME>Purchase</VOUCHERTYPENAME><PARTYLEDGERNAME>ABC Pharma</PARTYLEDGERNAME>"
                            "<AMOUNT>5000.00</AMOUNT><DATE>20260401</DATE><REFERENCE>INV-101</REFERENCE>"
                            "<ISCANCELLED>No</ISCANCELLED><VOUCHERNUMBER>QA-1</VOUCHERNUMBER>"
                            "<ALLLEDGERENTRIES.LIST><LEDGERNAME>ABC Pharma</LEDGERNAME><AMOUNT>5000</AMOUNT></ALLLEDGERENTRIES.LIST>"
                            "<ALLLEDGERENTRIES.LIST><LEDGERNAME>Purchase Account</LEDGERNAME><AMOUNT>-5000</AMOUNT></ALLLEDGERENTRIES.LIST></V>" if imports else ""),
            }
            return ET.fromstring("<R><STATUS>1</STATUS><COLLECTION>" + rows[kind] + "</COLLECTION></R>")
        send.side_effect = reply
        draft = self.draft()
        preview = self.call("preview", **draft)
        self.assertEqual(preview.status_code, 200, preview.data)
        self.assertFalse(imports)
        body = dict(draft, token=preview.data["token"], confirmed=True)
        result = self.call("post", **body)
        self.assertEqual(result.data["status"], "Posted")
        self.assertEqual(self.call("post", **body).status_code, 409)
        self.assertEqual(len(imports), 1)
        self.assertEqual(imports[0].findtext(".//VOUCHERTYPENAME"), "Purchase")
        self.assertEqual([x.text for x in imports[0].findall(".//AMOUNT")], ["5000.00", "-5000.00"])

    @patch.object(tally, "preflight")
    @patch.object(tally, "publish", side_effect=tally.Blocked("timeout"))
    def test_timeout(self, publish, check):
        draft = self.draft()
        preview = self.call("preview", **draft)
        body = dict(draft, token=preview.data["token"], confirmed=True)
        failed = self.call("post", **body)
        self.assertEqual(failed.status_code, 409)
        self.assertEqual(failed.data["category"], "IMPORT_UNCERTAIN")
        self.assertTrue(failed.data["timestamp"] and failed.data["correlation_id"])
        self.assertNotIn(self.data["party"], failed.data["detail"])
        self.assertEqual(ScannedBill.objects.get().status, "Check Tally")
        self.assertEqual(self.call("post", **body).status_code, 409)
        publish.assert_called_once()
        with patch.object(tally, "verify_existing", return_value="QA-2") as verify:
            result = self.call("reconcile", **draft)
            self.assertEqual(result.data["status"], "Posted")
            self.assertEqual(verify.call_args.args[0]["entries"], publish.call_args.args[0]["entries"])


from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from django.db import connections
from django.test import TransactionTestCase


@override_settings(DEBUG=True, TALLY_LOCAL_SAMPLE=True, TALLY_PURCHASE_USERS={})
class ScanRace(TransactionTestCase):
    setUp = ScannerFlow.setUp
    call = ScannerFlow.call
    draft = ScannerFlow.draft

    @patch.object(tally, "publish", return_value="QA-3")
    @patch.object(tally, "preflight")
    def test_single_claim(self, preflight, publish):
        draft = self.draft()
        preview = self.call("preview", **draft)
        body = dict(draft, token=preview.data["token"], confirmed=True)
        barrier = Barrier(2, timeout=10)
        preflight.side_effect = lambda bill: barrier.wait()

        def worker():
            try:
                return self.call("post", **body).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda _: worker(), range(2)))
        self.assertEqual(sorted(results), [200, 409])
        publish.assert_called_once()
