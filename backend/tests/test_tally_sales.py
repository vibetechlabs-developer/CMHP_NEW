from types import SimpleNamespace
from unittest.mock import patch
from xml.etree import ElementTree as ET

from django.test import SimpleTestCase, override_settings
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.bmr import tally_sales as tally
from apps.bmr.tally_views import TallySalesView, sample_allowed, sample_bill

CONFIG = {"company": "QA & Co", "operators": [47], "sales": "Sales",
          "cgst": "CGST", "sgst": "SGST", "rounding": "Round off"}
DATA = {"invoice_no": "A&1", "total": 118, "sheetData": {
    "company_name": "Demo", "consignee_name": "Client", "invoice_no": "A&1",
    "invoice_date": "01.04.2026", "lines": [
        {"description": "Sample", "qty": 2, "rate": "50", "cgst_rate": 9, "sgst_rate": 9}
    ]}}


class TallySalesTests(SimpleTestCase):
    def setUp(self):
        self.bill = tally.invoice(DATA, "Client", CONFIG)
        audit = patch("apps.bmr.tally_views.record")
        audit.start()
        self.addCleanup(audit.stop)

    @override_settings(DEBUG=True, TALLY_LOCAL_SAMPLE=True)
    def test_sample_confined_to_local_mapped_admin(self):
        user = SimpleNamespace(pk=47, is_superuser=True)
        config = dict(CONFIG, company="CMHP PHARMA TEST", sales="Sales Account")
        self.assertTrue(sample_allowed(user, config))
        self.assertFalse(sample_allowed(user, dict(config, company="Other")))
        self.assertFalse(sample_allowed(user, dict(config, operators=[])))
        with self.settings(DEBUG=False):
            self.assertFalse(sample_allowed(user, config))
        user.is_superuser = False
        self.assertFalse(sample_allowed(user, config))
        bill = sample_bill({"qty": 20, "rate": 70, "total": 1, "party": "Other"}, config)
        self.assertEqual((bill["total"], bill["party"]), ("1400.00", "XYZ Medical"))
        self.assertIn("TEST ONLY", tally.voucher(bill).findtext(".//NARRATION"))
        with self.assertRaises(tally.Blocked):
            sample_bill({"qty": -1, "rate": 10}, config)

    def test_balanced_accounting_only(self):
        xml = ET.fromstring(ET.tostring(tally.voucher(self.bill)))
        self.assertEqual(xml.findtext(".//SVCURRENTCOMPANY"), "QA & Co")
        self.assertEqual(xml.findtext(".//REFERENCE"), "A&1")
        self.assertEqual([x.text for x in xml.findall(".//AMOUNT")],
                         ["-118.00", "100.00", "9.00", "9.00"])
        self.assertNotIn(b"INVENTORY", ET.tostring(xml))

    def test_outgoing_xml_is_valid_and_escapes_dynamic_text(self):
        payload = tally.validate_request_xml(tally.voucher(self.bill))
        self.assertIn(b"QA &amp; Co", payload)
        self.assertIn(b"A&amp;1", payload)
        parsed = ET.fromstring(payload)
        self.assertEqual(parsed.findtext(".//SVCURRENTCOMPANY"), "QA & Co")
        self.assertEqual(parsed.findtext(".//REFERENCE"), "A&1")

    def test_outgoing_xml_rejects_illegal_control_character_with_path(self):
        bill = dict(self.bill, narration="bad\x01value")
        with self.assertRaisesRegex(tally.Blocked, r"VOUCHER.*NARRATION.*text"):
            tally.validate_request_xml(tally.voucher(bill))

    def test_bad_total_or_party(self):
        for data, customer in [(dict(DATA, total=119), "Client"), (DATA, "Other")]:
            with self.assertRaises(tally.Blocked):
                tally.invoice(data, customer, CONFIG)

    @patch.object(tally, "collection", return_value=[ET.fromstring('<COMPANY NAME="Other"/>')])
    def test_wrong_company(self, read):
        with self.assertRaises(tally.Blocked):
            tally.preflight(self.bill)
        read.assert_called_once_with("Company")

    @patch.object(tally, "collection")
    def test_reference_duplicate(self, read):
        read.return_value = [ET.fromstring("<VOUCHER><VOUCHERTYPENAME>Sales</VOUCHERTYPENAME>"
                                          "<REFERENCE>a&amp;1</REFERENCE></VOUCHER>")]
        self.assertEqual(len(tally.find_existing(self.bill)), 1)

    @patch.object(tally, "check_company")
    @patch.object(tally, "send")
    @patch.object(tally, "find_existing")
    def test_confirm_readback(self, find, send, guard):
        send.return_value = ET.fromstring("<R><CREATED>1</CREATED><ERRORS>0</ERRORS></R>")
        row = ET.fromstring("<V><PARTYLEDGERNAME>Client</PARTYLEDGERNAME><AMOUNT>-118</AMOUNT>"
                            "<DATE>20260401</DATE><REFERENCE>A&amp;1</REFERENCE><VOUCHERNUMBER>6</VOUCHERNUMBER></V>")
        tally.field(row, "ISCANCELLED", "No")
        row.extend(tally.voucher(self.bill).findall(".//ALLLEDGERENTRIES.LIST"))
        find.return_value = [row]
        self.assertEqual(tally.publish(self.bill), "6")
        row.find("AMOUNT").text = "100"
        with self.assertRaises(tally.Blocked):
            tally.publish(self.bill)

    def call(self, body):
        req = APIRequestFactory().post("/", body, format="json")
        force_authenticate(req, user=SimpleNamespace(pk=47, is_authenticated=True))
        with patch.object(TallySalesView, "access", return_value=(SimpleNamespace(pk=3), CONFIG)):
            return TallySalesView.as_view()(req, company_id=3)

    @patch("apps.bmr.tally_views.events")
    @patch("apps.bmr.tally_views.issued")
    @patch.object(tally, "preflight")
    @patch.object(tally, "publish")
    def test_preview_and_tamper(self, post, preflight, snapshot, events):
        events.return_value.order_by.return_value.first.return_value = None
        snapshot.return_value = (SimpleNamespace(pk=7), self.bill)
        result = self.call({"id": 2, "action": "preview", "total": 1})
        self.assertEqual(result.data["bill"]["total"], "118.00")
        self.assertEqual(self.call({"id": 2, "action": "post", "token": result.data["token"]+"x"}).status_code, 400)
        post.assert_not_called()

    @patch("apps.bmr.tally_views.events")
    @patch.object(tally, "publish")
    def test_claim_after_timeout_blocks_retry(self, post, events):
        events.return_value.order_by.return_value.first.return_value = SimpleNamespace(action="tally.claimed")
        self.assertEqual(self.call({"id": 2, "action": "post"}).status_code, 409)
        post.assert_not_called()

    @override_settings(TALLY_SALES={})
    def test_no_default_operator(self):
        with patch("apps.bmr.tally_views._get_company_for_page_access", return_value=SimpleNamespace(code="ERP")), \
                patch("apps.bmr.tally_views.TallyMapping.objects") as mappings:
            mappings.filter.return_value.first.return_value = None
            req = APIRequestFactory().post("/", {"id": 2}, format="json")
            force_authenticate(req, user=SimpleNamespace(pk=47, is_authenticated=True))
            self.assertEqual(TallySalesView.as_view()(req, company_id=3).status_code, 403)
