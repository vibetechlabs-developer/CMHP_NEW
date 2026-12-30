from copy import deepcopy
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from xml.etree import ElementTree as ET

from django.test import SimpleTestCase, override_settings
from apps.bmr import tally_sales as bridge
from apps.bmr.scanned_invoices import accounting, validate
from tally_qa import CONFIG, fixtures, reconcile
from tally_qa_capture import allowed, capture, sanitized


@override_settings(DEBUG=True, TALLY_LOCAL_SAMPLE=True, TALLY_PORT=9000)
class PhaseThree(SimpleTestCase):
    def setUp(self):
        self.rows = [row for _, row in fixtures()]
        self.receipts = {r["reference"]: str(i) for i, r in enumerate(self.rows, 1)}
        self.mock_book = [dict(r, cancelled=False, voucher=self.receipts[r["reference"]]) for r in deepcopy(self.rows)]

    @patch.object(bridge, "send")
    def test_only_discovery_may_omit_the_dummy_company(self, send):
        send.return_value = ET.fromstring("<R><STATUS>1</STATUS><COLLECTION/></R>")
        for kind in ("Company", "Ledger", "Voucher"):
            bridge.collection(kind)
            self.assertEqual(allowed(send.call_args.args[0]), kind == "Company")
            bridge.collection(kind, CONFIG["company"])
            root = send.call_args.args[0]
            self.assertEqual(allowed(root), kind != "Company")
            root.find(".//SVCURRENTCOMPANY").text = "OTHER"
            self.assertFalse(allowed(root))
            bridge.field(root, "SVCURRENTCOMPANY", CONFIG["company"])
            self.assertFalse(allowed(root))

    def test_financial_vectors(self):
        for raw, row in fixtures():
            with self.subTest(case=row["reference"]):
                data, _ = validate(raw)
                bill = accounting(data, CONFIG, None, SimpleNamespace(is_superuser=True))
                self.assertEqual(row["entries"], bill["entries"])
                self.assertEqual(float(row["total"]), float(bill["total"]))
                self.assertTrue(allowed(bridge.voucher(bill)))
                bill["company"] = "Wrong company"
                self.assertFalse(allowed(bridge.voucher(bill)))

    def test_reconciliation(self):
        self.assertEqual(reconcile(self.receipts, self.mock_book), [])
        self.mock_book[0].update(cgst="89", sgst="91")
        self.mock_book[0]["entries"][2]["amount"] = "89"
        self.mock_book[0]["entries"][3]["amount"] = "91"
        differences = reconcile(self.receipts, self.mock_book)
        for field in ("period Sales cgst", "period Sales sgst", "document", "net movement"):
            self.assertTrue(any(line.startswith(field) for line in differences))

    def test_missing_duplicate_and_cancellation(self):
        self.assertTrue(reconcile(self.receipts, self.mock_book[1:]))
        self.assertTrue(reconcile(self.receipts, self.mock_book * 2))
        for change in (dict(cancelled=True), dict(voucher="wrong")):
            with self.assertRaises(ValueError):
                reconcile(self.receipts, [dict(self.mock_book[0], **change)] + self.mock_book[1:])

    def test_response_redaction(self):
        raw = b'<R><LEDGER NAME="secret"><GUID>secret</GUID><LINEERROR>secret</LINEERROR></LEDGER></R>'
        self.assertNotIn("secret", sanitized(raw))
        self.assertNotIn("secret", sanitized(b"<broken secret"))

    @patch.object(HTTPConnection, "getresponse")
    @patch.object(HTTPConnection, "request")
    def test_drop_and_restart(self, request, response):
        response.return_value.status = 200
        response.return_value.read.return_value = b"<R><CREATED>1</CREATED><ERRORS>0</ERRORS></R>"
        row = self.rows[-1]
        xml = bridge.voucher(dict(row, company=CONFIG["company"], narration="QA ITEM 1 (1 x 101)"))
        with TemporaryDirectory() as directory:
            with patch.object(bridge, "HTTPConnection", capture(Path(directory), True)):
                with self.assertRaises(bridge.Blocked) as error:
                    bridge.send(xml)
                self.assertEqual(error.exception.category, "CONNECTION_TIMEOUT")
            with patch.object(bridge, "HTTPConnection", capture(Path(directory), False)):
                with self.assertRaises(bridge.Blocked):
                    bridge.send(xml)
            request.assert_called_once()

    @patch.object(bridge, "send")
    def test_fy_boundaries(self, send):
        from datetime import date
        send.return_value = ET.fromstring("<R><STATUS>1</STATUS><COLLECTION/></R>")
        for day, year in [(date(2026, 3, 31), 2025), (date(2026, 4, 1), 2026)]:
            bridge.voucher_rows(CONFIG["company"], day)
            root = send.call_args.args[0]
            self.assertTrue(allowed(root))
            self.assertEqual(root.findtext(".//SVFROMDATE"), f"{year}0401")
            self.assertEqual(root.findtext(".//SVTODATE"), f"{year+1}0331")


from django.test import TestCase
from tests import test_invoice_scanner as scanner
from tally_qa import MASTERS


@override_settings(DEBUG=True, TALLY_LOCAL_SAMPLE=True, TALLY_PORT=9000, TALLY_SALES={})
class QAFlow(TestCase):
    setUp = scanner.ScannerFlow.setUp
    call = scanner.ScannerFlow.call
    draft = scanner.ScannerFlow.draft

    @patch.object(HTTPConnection, "getresponse")
    @patch.object(HTTPConnection, "request")
    def test_six_postings_and_lost_response(self, request, response):
        self.mapping.ledgers = {k: v[0] for k, v in MASTERS.items()
                                if k not in ("customer", "supplier", "discount")}
        self.mapping.save()
        imports = []
        book = []
        receipts = {}
        expected = {r["reference"]: r for _, r in fixtures()}

        def reply():
            root = ET.fromstring(request.call_args.args[2])
            kind = root.findtext(".//COLLECTION/TYPE")
            if kind is None:
                ref = root.findtext(".//REFERENCE")
                imports.append(ref)
                number = str(len(imports))
                actual = [(x.findtext("LEDGERNAME"), x.findtext("AMOUNT"))
                          for x in root.findall(".//ALLLEDGERENTRIES.LIST")]
                self.assertEqual(actual, [(x["ledger"], x["amount"]) for x in expected[ref]["entries"]])
                book.append(dict(expected[ref], voucher=number, cancelled=False))
                data = b"<R><CREATED>1</CREATED><ERRORS>0</ERRORS></R>"
            else:
                result = ET.fromstring("<R><STATUS>1</STATUS><COLLECTION/></R>")
                rows = result.find("COLLECTION")
                if kind == "Company":
                    ET.SubElement(rows, "COMPANY", NAME=CONFIG["company"])
                elif kind == "Ledger":
                    for name, group in MASTERS.values():
                        bridge.field(ET.SubElement(rows, "LEDGER", NAME=name), "PARENT", group)
                else:
                    self.assertEqual(kind, "Voucher")
                    for row in book:
                        v = ET.SubElement(rows, "VOUCHER")
                        for key, value in dict(VOUCHERTYPENAME=row["kind"], REFERENCE=row["reference"],
                                PARTYLEDGERNAME=row["party"], ISCANCELLED="No", VOUCHERNUMBER=row["voucher"],
                                DATE="20260401", AMOUNT=row["entries"][0]["amount"]).items():
                            bridge.field(v, key, value)
                        for line in row["entries"]:
                            item = ET.SubElement(v, "LEDGERENTRIES.LIST")
                            bridge.field(item, "LEDGERNAME", line["ledger"])
                            bridge.field(item, "AMOUNT", line["amount"])
                data = ET.tostring(result)
            return SimpleNamespace(status=200, read=lambda size: data)

        response.side_effect = reply
        with TemporaryDirectory() as folder, patch.object(bridge, "HTTPConnection", capture(Path(folder), True)):
            for self.data, row in fixtures():
                draft = self.draft()
                preview = self.call("preview", **draft)
                self.assertEqual(preview.status_code, 200, preview.data)
                body = dict(draft, token=preview.data["token"], confirmed=True)
                result = self.call("post", **body)
                if row["reference"].endswith("ROUND"):
                    self.assertEqual(result.data["category"], "IMPORT_UNCERTAIN")
                    self.assertEqual(self.call("post", **body).status_code, 409)
                    result = self.call("reconcile", **draft)
                self.assertEqual(result.data["status"], "Posted")
                receipts[row["reference"]] = result.data["voucher"]
        self.assertEqual(imports, list(expected))
        self.assertEqual(reconcile(receipts, book), [])
