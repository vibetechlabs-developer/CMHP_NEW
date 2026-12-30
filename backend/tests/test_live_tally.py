from datetime import date
from types import SimpleNamespace
from unittest.mock import patch
from xml.etree import ElementTree as ET

from django.test import SimpleTestCase, override_settings
from rest_framework.exceptions import PermissionDenied
from rest_framework.test import APIRequestFactory, force_authenticate

from apps.bmr import live_tally as live, tally_sales as tally
from apps.bmr.live_tally_views import LiveTallyView, tally_company_name

PRODUCTION_COMPANY = "CMHP PRIVATE LIMITED"


def exported(rows=""):
    return ET.fromstring(f"<ENVELOPE><HEADER><STATUS>1</STATUS></HEADER><BODY><COLLECTION>{rows}</COLLECTION></BODY></ENVELOPE>")


class LiveTallyTests(SimpleTestCase):
    def setUp(self):
        self.audit = patch("apps.bmr.live_tally_views.record")
        self.audit.start()
        self.addCleanup(self.audit.stop)
        self.history = patch("apps.bmr.live_tally_views.AuditLog.objects")
        self.history.start()
        self.addCleanup(self.history.stop)

    def test_export_only_and_scoped_date(self):
        with patch.object(tally, "send", return_value=exported()) as send:
            live.export("Voucher", PRODUCTION_COMPANY, date(2026, 4, 1), 42, entries=True)
        root = ET.fromstring(ET.tostring(send.call_args.args[0]))
        self.assertEqual(root.findtext(".//TALLYREQUEST"), "Export")
        self.assertEqual(root.findtext(".//SVCURRENTCOMPANY"), PRODUCTION_COMPANY)
        self.assertEqual(root.findtext(".//SVFROMDATE"), "20260401")
        self.assertEqual(root.findtext(".//SVTODATE"), "20260401")
        self.assertIn("$MasterID = 42", root.findtext(".//SYSTEM"))
        self.assertNotIn("Import", ET.tostring(root, encoding="unicode"))
        with self.assertRaises(ValueError):
            live.export("Voucher", PRODUCTION_COMPANY)
        with self.assertRaises(ValueError):
            live.export("Ledger", PRODUCTION_COMPANY, master_id=1)

    @override_settings(TALLY_COMPANY_NAMES={"CMHP": PRODUCTION_COMPANY})
    def test_company_name_mapping_and_fallback(self):
        self.assertEqual(tally_company_name(SimpleNamespace(code="CMHP", legal_name="CMHP")), PRODUCTION_COMPANY)
        self.assertEqual(tally_company_name(SimpleNamespace(code="OTHER", legal_name="Other Legal")), "Other Legal")
        mapped = SimpleNamespace(code="TEJ", legal_name="Tej Biocare",
                                 tallymapping=SimpleNamespace(destination="TEJ BIOCARE"))
        self.assertEqual(tally_company_name(mapped), "TEJ BIOCARE")
        with self.assertRaises(tally.Blocked):
            tally_company_name(SimpleNamespace(code="OTHER", legal_name=""))

    @override_settings(TALLY_COMPANY_NAMES={"CMHP": PRODUCTION_COMPANY})
    @patch("apps.bmr.live_tally_views._get_company_for_page_access")
    @patch.object(tally, "send")
    def test_view_uses_mapping_and_rejects_mismatched_tally(self, send, access):
        access.return_value = SimpleNamespace(code="CMHP", legal_name="CMHP")
        send.return_value = exported("<COMPANY NAME='Other'/>")
        request = APIRequestFactory().get("/")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True, is_superuser=True))
        response = LiveTallyView.as_view()(request, company_id=2, resource="ledgers")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["category"], "COMPANY_NOT_FOUND")
        self.assertIn(PRODUCTION_COMPANY, response.data["detail"])
        send.assert_called_once()

    @override_settings(TALLY_COMPANY_NAMES={"CMHP": ""})
    def test_invalid_mapping_does_not_silently_fall_back(self):
        with self.assertRaises(tally.Blocked):
            tally_company_name(SimpleNamespace(code="CMHP", legal_name="CMHP"))

    def test_unscoped_reports_are_rejected(self):
        with patch.object(tally, "send") as send:
            with self.assertRaises(ValueError):
                live.export("Ledger")
            with self.assertRaises(tally.Blocked):
                live.verify_company("")
            send.assert_not_called()

    def test_open_company_must_match_before_scoped_export(self):
        with patch.object(tally, "send", return_value=exported("<COMPANY NAME='Other'/>")) as send:
            with self.assertRaises(tally.Blocked):
                live.verify_company(PRODUCTION_COMPANY)
            self.assertEqual(send.call_count, 1)
            self.assertEqual(send.call_args.args[0].findtext(".//NATIVEMETHOD"), "Name")

    def test_verified_company_is_scoped(self):
        with patch.object(tally, "send", return_value=exported('<COMPANY NAME="CMHP PRIVATE LIMITED"/>')) as send:
            self.assertEqual(live.verify_company(PRODUCTION_COMPANY)["Name"], PRODUCTION_COMPANY)
            self.assertIsNone(send.call_args_list[0].args[0].find(".//SVCURRENTCOMPANY"))
            self.assertEqual(send.call_args_list[1].args[0].findtext(".//SVCURRENTCOMPANY"), PRODUCTION_COMPANY)

    def test_ledger_balance_methods_and_company_identity(self):
        with patch.object(tally, "send", return_value=exported("<COMPANY NAME='Other'/>")):
            with self.assertRaises(tally.Blocked):
                live.verify_company("CMHP PRIVATE LIMITED")
        with patch.object(tally, "send", return_value=exported()) as send:
            live.export("Ledger", "CMHP PRIVATE LIMITED")
        methods = send.call_args.args[0].findtext(".//NATIVEMETHOD")
        self.assertIn("OpeningBalance", methods)
        self.assertIn("ClosingBalance", methods)

    def test_day_and_detail_are_checked_locally(self):
        xml = exported("<VOUCHER><DATE>20260401</DATE><MASTERID>  42  </MASTERID>"
                       "<ALLLEDGERENTRIES.LIST><LEDGERNAME>Party</LEDGERNAME><AMOUNT>-100</AMOUNT>"
                       "</ALLLEDGERENTRIES.LIST></VOUCHER><VOUCHER><DATE>20260402</DATE><MASTERID>43</MASTERID></VOUCHER>")
        with patch.object(tally, "send", return_value=xml):
            self.assertEqual(len(live.voucher_day(PRODUCTION_COMPANY, date(2026, 4, 1))), 1)
            self.assertEqual(live.voucher_day(PRODUCTION_COMPANY, date(2026, 4, 1))[0]["id"], "42")
            self.assertEqual(live.voucher_detail(PRODUCTION_COMPANY, date(2026, 4, 1), 42)["entries"],
                             [{"ledger": "Party", "amount": "-100", "deemed_positive": ""}])
            with self.assertRaises(tally.Blocked):
                live.voucher_detail(PRODUCTION_COMPANY, date(2026, 4, 1), 43)

    def test_invalid_master_ids_are_not_exposed_as_routes(self):
        for raw in ("", "   ", "12x", "0", "１２"):
            row = ET.fromstring(f"<VOUCHER><MASTERID>{raw}</MASTERID></VOUCHER>")
            self.assertEqual(live.voucher_row(row)["id"], "")
        self.assertEqual(live.master_id_value(ET.fromstring('<VOUCHER MASTERID=" 0017378 "/>')), "17378")

    def test_permissions_and_methods(self):
        factory = APIRequestFactory()
        view = LiveTallyView.as_view()
        with patch("apps.bmr.live_tally_views.live.verify_company") as verify:
            response = view(factory.get("/"), company_id=1, resource="company")
            self.assertIn(response.status_code, (401, 403))
            verify.assert_not_called()
            request = factory.post("/", {}, format="json")
            force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
            response = view(request, company_id=1, resource="company")
            self.assertEqual(response.status_code, 405)
            verify.assert_not_called()

    @patch("apps.bmr.live_tally_views._get_company_for_page_access", side_effect=PermissionDenied())
    @patch.object(live, "verify_company")
    def test_company_access_denied_before_tally(self, verify, access):
        request = APIRequestFactory().get("/")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True, is_superuser=False,
                                                         page_access_configured=True))
        response = LiveTallyView.as_view()(request, company_id=2, resource="company")
        self.assertEqual(response.status_code, 403)
        access.assert_called_once()
        verify.assert_not_called()

    def test_unconfigured_user_cannot_read_reports(self):
        request = APIRequestFactory().get("/")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True, is_superuser=False,
                                                         page_access_configured=False))
        with patch.object(live, "verify_company") as verify:
            response = LiveTallyView.as_view()(request, company_id=2, resource="company")
            self.assertEqual(response.status_code, 403)
            verify.assert_not_called()

    @patch("apps.bmr.live_tally_views._get_company_for_page_access")
    @patch.object(live, "verify_company")
    def test_timeout_and_invalid_date(self, verify, access):
        access.return_value = SimpleNamespace(pk=1, code="CMHP", legal_name=PRODUCTION_COMPANY)
        verify.side_effect = tally.Blocked("Tally timed out.", "CONNECTION_TIMEOUT")
        request = APIRequestFactory().get("/")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True, is_superuser=True))
        response = LiveTallyView.as_view()(request, company_id=1, resource="company")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["category"], "CONNECTION_TIMEOUT")
        verify.side_effect = None
        verify.return_value = {"Name": "Company"}
        request = APIRequestFactory().get("/", {"date": "bad"})
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True, is_superuser=True))
        response = LiveTallyView.as_view()(request, company_id=1, resource="vouchers")
        self.assertEqual(response.status_code, 400)

    @override_settings(TALLY_COMPANY_NAMES={"TEJ": "TEJ BIOCARE"})
    @patch("apps.bmr.live_tally_views._get_company_for_page_access")
    @patch.object(live, "verify_company")
    def test_other_erp_company_uses_its_exact_company_mapping(self, verify, access):
        access.return_value = SimpleNamespace(pk=3, code="TEJ", legal_name="Tej Biocare")
        verify.return_value = {"Name": "TEJ BIOCARE"}
        request = APIRequestFactory().get("/")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True, is_superuser=True))
        response = LiveTallyView.as_view()(request, company_id=3, resource="company")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["company"]["Name"], "TEJ BIOCARE")
        verify.assert_called_once_with("TEJ BIOCARE")
