from copy import deepcopy
from unittest.mock import patch
from xml.etree import ElementTree as ET

from django.test import SimpleTestCase
from apps.bmr import tally_sales as t
from apps.bmr.scanned_invoices import validate
from tests.test_tally_sales import CONFIG, DATA


class BridgeAudit(SimpleTestCase):
    def setUp(self):
        self.bill = t.invoice(DATA, "Client", CONFIG)

    @patch.object(t, "HTTPConnection")
    def test_transport(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b"<R/>"
        request = ET.fromstring("<ENVELOPE><HEADER><TALLYREQUEST>Export</TALLYREQUEST></HEADER><BODY/></ENVELOPE>")
        self.assertEqual(t.send(request).tag, "R")
        for code, raw in [(500, b"<R/>"), (200, b""), (200, b"<"), (200, b"<!DOCTYPE R><R/>")]:
            with self.subTest(code=code, raw=raw), self.assertRaises(t.Blocked):
                response.status, response.read.return_value = code, raw
                t.send(request)
        for error in (TimeoutError(), ConnectionRefusedError()):
            connection.return_value.request.side_effect = error
            with self.assertRaises(t.Blocked):
                t.send(request)

    def test_unsupported(self):
        for kind in ("Credit Note", "Debit Note", "Receipt", "Payment", "Contra", "Journal"):
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "voucher type"):
                validate(dict(kind=kind, number="1", party="QA", date="2026-04-01", tax="None"))

    @patch.object(t, "collection")
    def test_company_and_ledger(self, read):
        for names in ([], ["QA", "Other"]):
            read.return_value = [ET.Element("COMPANY", NAME=n) for n in names]
            with self.assertRaises(t.Blocked):
                t.check_company("QA")
        read.side_effect = [[ET.Element("COMPANY", NAME=CONFIG["company"])], []]
        with self.assertRaisesRegex(t.Blocked, "ledger"):
            t.preflight(self.bill)

    @patch.object(t, "check_company")
    @patch.object(t, "find_existing")
    def test_wrong_split(self, find, guard):
        row = t.voucher(self.bill).find(".//VOUCHER")
        for key, value in dict(AMOUNT="-118", VOUCHERNUMBER="6", ISCANCELLED="No").items():
            t.field(row, key, value)
        find.return_value = [row]
        self.assertEqual(t.verify_existing(self.bill), "6")
        lines = row.findall("ALLLEDGERENTRIES.LIST")
        lines[2].find("AMOUNT").text = "8"
        lines[3].find("AMOUNT").text = "10"
        with self.assertRaises(t.Blocked):
            t.verify_existing(self.bill)

    def test_offsetting_rates(self):
        data = deepcopy(DATA)
        line = data["sheetData"]["lines"][0]
        data["sheetData"]["lines"] = [dict(line, qty=1, cgst_rate=a, sgst_rate=b)
                                       for a, b in [(18, 0), (0, 18)]]
        with self.assertRaises(t.Blocked):
            t.invoice(data, "Client", CONFIG)

    @patch.object(t, "check_company")
    @patch.object(t, "send")
    @patch.object(t, "verify_existing", return_value="6")
    def test_rejection(self, verify, send, guard):
        for extra in ("<LINEERROR>Rejected</LINEERROR>", "<ALTERED>1</ALTERED>", "<STATUS>0</STATUS>"):
            with self.subTest(extra=extra), self.assertRaises(t.Blocked):
                send.return_value = ET.fromstring(f"<R><CREATED>1</CREATED><ERRORS>0</ERRORS>{extra}</R>")
                t.publish(self.bill)

    def test_invalid_port(self):
        with self.settings(TALLY_PORT=65536), self.assertRaises(t.Blocked):
            t.send(ET.Element("E"))

    def test_cancelled_or_partial(self):
        row = t.voucher(self.bill).find(".//VOUCHER")
        for key, value in dict(AMOUNT="-118", VOUCHERNUMBER="6", ISCANCELLED="Yes").items():
            t.field(row, key, value)
        with patch.object(t, "check_company"), patch.object(t, "find_existing", return_value=[row]):
            with self.assertRaises(t.Blocked):
                t.verify_existing(self.bill)
            row.find("ISCANCELLED").text = "No"
            row.remove(row.find("ALLLEDGERENTRIES.LIST"))
            with self.assertRaises(t.Blocked):
                t.verify_existing(self.bill)

    def test_period(self):
        from tally_reconcile import compare
        sale = dict(self.bill, kind="Sales", taxable=100, cgst=9, sgst=9, igst=0, discount=0, rounding=0)
        self.assertEqual(compare([sale], [sale]), [])
        changed = deepcopy(sale)
        changed.update(cgst=8, sgst=10)
        changed["entries"][2]["amount"] = "8"
        changed["entries"][3]["amount"] = "10"
        self.assertEqual(len(compare([sale], [changed])), 6)
        self.assertIn("period Sales count ERP=1 Tally=2", compare([sale], [sale, sale]))
