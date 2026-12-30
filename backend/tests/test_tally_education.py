from io import BytesIO
from unittest.mock import patch
from xml.etree import ElementTree as ET

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from openpyxl import Workbook
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.audit.models import AuditLog
from apps.bmr import tally_sales as tally
from apps.bmr.demo_statement import statement
from apps.bmr.tally_education import EducationView, EducationSettings, bank_voucher
from tests import test_invoice_scanner as scanners

BANK = dict(kind="Receipt", direction="in", date="2026-04-01", party="QA Buyer",
            reference="TX1", bank="QA Bank", total="1180.00", narration="Receipt")
CSV = b"Date,Description,Reference,Debit,Credit\n01/04/2026,QA Buyer,TX1,,1180\n"


class StatementTests(SimpleTestCase):
    def test_csv(self):
        data = statement(SimpleUploadedFile("demo.csv", CSV))
        self.assertEqual(data[0]["amount"], "1180.00")
        self.assertEqual(data[0]["date"], "2026-04-01")

    def test_excel(self):
        workbook = Workbook()
        workbook.active.append(["Transaction Date", "Narration", "UTR", "Withdrawal", "Deposit"])
        workbook.active.append(["02/04/2026", "ABC", "X", 25.9, None])
        buffer = BytesIO()
        workbook.save(buffer)
        self.assertEqual(statement(SimpleUploadedFile("a.xlsx", buffer.getvalue()))[0]["amount"], "-25.90")

    def test_ambiguous_or_invalid(self):
        for raw in (CSV.replace(b",,1180", b",90,1180"), b"unrelated", CSV.replace(b"1180", b"1.333")):
            with self.assertRaises(ValueError):
                statement(SimpleUploadedFile("a.csv", raw))

    def test_bank_sign_and_readback(self):
        for kind, direction, sign in [("Receipt", "in", ""), ("Payment", "out", "-"),
                                      ("Contra", "in", ""), ("Contra", "out", "-")]:
            bill = bank_voucher(dict(BANK, kind=kind, direction=direction))
            self.assertEqual(bill["entries"][0]["amount"], sign + "1180.00")
            row = tally.voucher(bill).find(".//VOUCHER")
            for key, value in dict(AMOUNT=sign + "1180", VOUCHERNUMBER="QA1", ISCANCELLED="No").items():
                tally.field(row, key, value)
            with patch.object(tally, "check_company"), patch.object(tally, "find_existing", return_value=[row]):
                self.assertEqual(tally.verify_existing(bill), "QA1")
                row.find("ALLLEDGERENTRIES.LIST/AMOUNT").text = "0"
                with self.assertRaises(tally.Blocked):
                    tally.verify_existing(bill)

    def test_bank_restrictions(self):
        for changes in [dict(date="2026-04-03"), dict(direction="out"), dict(kind="Sales"),
                        dict(party="QA Bank"), dict(total="-10"), dict(total="0.001")]:
            with self.assertRaises(ValueError):
                bank_voucher(dict(BANK, **changes))


@override_settings(DEBUG=True, TALLY_LOCAL_SAMPLE=True, TALLY_SALES={})
class EducationTests(TestCase):
    setUp = scanners.ScannerFlow.setUp

    def call(self, action, **values):
        req = APIRequestFactory().post("/", {"action": action, **values},
                                       format="multipart" if "file" in values else "json")
        force_authenticate(req, self.actor)
        return EducationView.as_view()(req, company_id=self.company.pk)

    @patch.object(tally, "send", side_effect=AssertionError("No network"))
    def test_no_live_access(self, send):
        with self.settings(DEBUG=False):
            self.assertEqual(self.call("preview", bank=BANK).status_code, 403)
        self.mapping.destination = "OTHER"
        self.mapping.save()
        self.assertEqual(self.call("connect").status_code, 403)
        req = APIRequestFactory().post("/", {"company": "OTHER"}, format="json")
        force_authenticate(req, self.actor)
        self.assertEqual(EducationSettings.as_view()(req, company_id=self.company.pk).status_code, 403)
        send.assert_not_called()

    @patch.object(tally, "send", side_effect=AssertionError("No network"))
    def test_file_actions(self, send):
        result = self.call("statement", file=SimpleUploadedFile("a.csv", CSV))
        self.assertEqual(result.data["rows"][0]["reference"], "TX1")
        with patch("apps.bmr.invoice_ocr.scan", return_value=self.data):
            self.assertEqual(self.call("scan", file=SimpleUploadedFile("a.png", b"x")).data, self.data)
        self.assertFalse(AuditLog.objects.filter(action="tally.claimed").exists())

    @patch.object(tally, "collection", return_value=[ET.Element("COMPANY", NAME="Other")])
    def test_wrong_loaded_company(self, read):
        for body in (dict(bank=BANK), dict(bill=self.data)):
            self.assertEqual(self.call("preview", **body).data["category"], "COMPANY_NOT_FOUND")

    @patch.object(tally, "publish", return_value="A1")
    @patch.object(tally, "preflight")
    def test_invoice(self, check, publish):
        preview = self.call("preview", bill=self.data)
        self.assertEqual(preview.status_code, 200, preview.data)
        publish.assert_not_called()
        args = {k: preview.data[k] for k in ["id", "version", "token"]}
        self.assertEqual(self.call("post", **args).status_code, 409)
        self.assertEqual(self.call("post", confirmed=True, **args).data["voucher"], "A1")
        self.assertEqual(self.call("post", confirmed=True, **args).status_code, 409)
        publish.assert_called_once()

    @patch.object(tally, "publish", side_effect=tally.Blocked("timeout"))
    @patch.object(tally, "preflight")
    def test_lost_response(self, check, publish):
        preview = self.call("preview", bank=BANK)
        args = dict(token=preview.data["token"], confirmed=True)
        self.assertEqual(self.call("post", bank=dict(BANK, total="1"), **args).status_code, 409)
        self.assertEqual(self.call("post", bank=BANK, **args).data["category"], "IMPORT_UNCERTAIN")
        self.assertEqual(self.call("post", bank=BANK, **args).data["category"], "DUPLICATE_REFERENCE")
        with patch.object(tally, "verify_existing", return_value="QA-9"):
            self.assertEqual(self.call("verify", bank=BANK).data["voucher"], "QA-9")
        publish.assert_called_once()

