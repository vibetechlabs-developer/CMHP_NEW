from datetime import date
from unittest.mock import patch
from xml.etree import ElementTree as ET

from django.test import SimpleTestCase
from rest_framework.exceptions import PermissionDenied

from apps.bmr import live_tally as live, tally_sales as tally
from apps.bmr.invoice_lifecycle import require_mutable
from types import SimpleNamespace


class LiveAccountingTests(SimpleTestCase):
    def test_report_range_is_scoped_and_read_only(self):
        response = ET.fromstring("<R><STATUS>1</STATUS><COLLECTION/></R>")
        with patch.object(tally, "send", return_value=response) as send:
            live.export("Voucher", "CMHP PRIVATE LIMITED", date(2026, 4, 1),
                        entries=True, period=(date(2026, 4, 1), date(2026, 4, 30)))
        root = send.call_args.args[0]
        self.assertEqual(root.findtext(".//TALLYREQUEST"), "Export")
        self.assertEqual(root.findtext(".//SVCURRENTCOMPANY"), "CMHP PRIVATE LIMITED")
        self.assertEqual(root.findtext(".//SVFROMDATE"), "20260401")
        self.assertEqual(root.findtext(".//SVTODATE"), "20260430")
        self.assertIn("AllLedgerEntries", root.findtext(".//NATIVEMETHOD"))

    def test_summary_uses_real_ledger_groups_and_tax_heads(self):
        row = ET.fromstring("""<VOUCHER><DATE>20260401</DATE><MASTERID>42</MASTERID>
            <VOUCHERTYPENAME>Purchase</VOUCHERTYPENAME><AMOUNT>118</AMOUNT>
            <ALLLEDGERENTRIES.LIST><LEDGERNAME>Supplier</LEDGERNAME><AMOUNT>118</AMOUNT></ALLLEDGERENTRIES.LIST>
            <ALLLEDGERENTRIES.LIST><LEDGERNAME>Goods</LEDGERNAME><AMOUNT>-100</AMOUNT></ALLLEDGERENTRIES.LIST>
            <ALLLEDGERENTRIES.LIST><LEDGERNAME>Tax</LEDGERNAME><AMOUNT>-18</AMOUNT></ALLLEDGERENTRIES.LIST>
            </VOUCHER>""")
        catalog = {"Supplier": {"parent": "Sundry Creditors"},
                   "Goods": {"parent": "Materials"},
                   "Tax": {"parent": "Duties & Taxes", "tax_type": "GST", "gst_tax_type": "Integrated Tax"}}
        result = live.voucher_summary(row, catalog, {"Materials": "Purchase Accounts"})
        self.assertEqual((result["ledger"], result["taxable"], result["gst"], result["total"]),
                         ("Goods", "100", "18", "118"))
        catalog["Tax"]["gst_tax_type"] = ""
        result = live.voucher_summary(row, catalog, {"Materials": "Purchase Accounts"})
        self.assertIsNone(result["gst"])
        self.assertIsNone(result["taxable"])

    def test_report_filters_dates_and_types_and_rejects_duplicate_ids(self):
        row = ET.fromstring("<V><DATE>20260401</DATE><MASTERID>42</MASTERID><VOUCHERTYPENAME>Sales</VOUCHERTYPENAME></V>")
        def exports(kind, *args, **kwargs):
            if kind == "Voucher":
                return [row, row]
            return []
        with patch.object(live, "ledger_catalog", return_value={}), patch.object(live, "export", side_effect=exports):
            with self.assertRaises(tally.Blocked):
                live.voucher_report("CMHP PRIVATE LIMITED", "Sales", date(2026, 4, 1), date(2026, 4, 1))
        with self.assertRaises(ValueError):
            live.voucher_report("CMHP PRIVATE LIMITED", "Sales", date(2026, 4, 2), date(2026, 4, 1))

    def test_missing_gst_mapping_blocks_invoice(self):
        from tests.test_tally_sales import DATA, CONFIG
        config = dict(CONFIG, cgst="")
        with self.assertRaisesRegex(tally.Blocked, "cgst"):
            tally.invoice(DATA, "Client", config)

    @patch("apps.bmr.invoice_lifecycle.protected", return_value=True)
    def test_posted_or_dispatched_invoice_is_locked(self, protected):
        doc = SimpleNamespace(is_locked=False, status="COMPLETED")
        with self.assertRaises(PermissionDenied):
            require_mutable(object(), doc)

    def test_cancelled_invoice_cannot_be_edited(self):
        doc = SimpleNamespace(is_locked=False, status="CANCELLED")
        with self.assertRaises(PermissionDenied):
            require_mutable(object(), doc)
