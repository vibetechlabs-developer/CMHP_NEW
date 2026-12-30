"""Opt-in local QA process only. Never imported by the application."""
import argparse
from datetime import datetime, timezone
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import re
from uuid import uuid4
from xml.etree import ElementTree as ET

from tally_qa import COMPANY, CONFIG, fixtures

SAFE = set(CONFIG.values()) | {"Yes", "No", "Sales", "Purchase", "GST", "Central Tax",
    "State Tax", "Integrated Tax", "Sales Accounts", "Purchase Accounts", "Sundry Debtors",
    "Sundry Creditors", "Duties & Taxes", "Indirect Expenses", "Indirect Incomes"}
SAFE.update(row["reference"] for _, row in fixtures())


def sanitized(raw):
    if b"<!" in raw or b"\x00" in raw or len(raw) > 4_000_000:
        return "[unsupported XML withheld]"
    try:
        root = ET.fromstring(raw.replace(b"&#4;", b""))
    except (ET.ParseError, LookupError, ValueError):
        return "[invalid XML withheld]"
    for node in root.iter():
        name = node.get("NAME")
        node.attrib.clear()
        if name in SAFE:
            node.set("NAME", name)
        node.tail = None
        value = (node.text or "").strip()
        numeric = node.tag in {"STATUS", "CREATED", "ERRORS", "ALTERED", "DELETED", "CANCELLED",
            "IGNORED", "EXCEPTIONS", "AMOUNT", "DATE", "VOUCHERNUMBER"}
        if value and value not in SAFE and not (numeric and re.fullmatch(r"-?\d{1,12}(\.\d{1,4})?", value)):
            node.text = "[redacted]"
    return ET.tostring(root, encoding="unicode")


def allowed(root):
    if root.findtext("./HEADER/TALLYREQUEST") == "Export":
        kinds = root.findall(".//COLLECTION/TYPE")
        targets = root.findall(".//SVCURRENTCOMPANY")
        if len(kinds) != 1 or root.find(".//IMPORTDATA") is not None:
            return False
        # Only discovery may omit a destination. Never fall back to the active books.
        if kinds[0].text == "Company":
            return not targets
        return (kinds[0].text in {"Voucher", "Ledger"}
                and len(targets) == 1 and targets[0].text == COMPANY)
    from apps.bmr import tally_sales as t
    for draft, expected in fixtures():
        narration = ", ".join(f"{x['name']} ({x['qty']} x {x['rate']})" for x in draft["items"])
        if ET.tostring(root) == ET.tostring(t.voucher(dict(expected, company=COMPANY, narration=narration))):
            return True
    return False


def capture(folder, drop):
    from apps.bmr import tally_sales as t

    class Recorder(HTTPConnection):
        def request(self, method, url, body, headers):
            root = ET.fromstring(body)
            if (self.host != "127.0.0.1" or self.port != 9000 or method != "POST" or url != "/"
                    or not allowed(root)):
                raise t.Blocked("Request outside QA fixtures.")
            self.reference = root.findtext(".//REFERENCE")
            self.path = folder / (uuid4().hex + ".json")
            self.event = dict(time=datetime.now(timezone.utc).isoformat(), reference=self.reference,
                              request=body.decode("utf8"), http=None, response=None)
            self.path.write_text(json.dumps(self.event), encoding="utf8")
            if self.reference:
                # Additional process-independent guard after the ERP claim.
                try:
                    (folder / (self.reference + ".claim")).touch(exist_ok=False)
                except FileExistsError:
                    raise t.Blocked("QA import already attempted.")
            super().request(method, url, body, headers)

        def getresponse(self):
            response = super().getresponse()
            self.event["http"] = response.status
            self.path.write_text(json.dumps(self.event), encoding="utf8")
            read = response.read

            def captured_read(size):
                raw = read(size)
                self.event["response"] = sanitized(raw)
                self.path.write_text(json.dumps(self.event, indent=2), encoding="utf8")
                if drop and self.reference == "CMHP-QA3-ROUND":
                    raise TimeoutError("QA simulated lost reply")
                return raw

            response.read = captured_read
            return response
    return Recorder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--isolated-company", required=True, choices=[COMPANY])
    parser.add_argument("--edition", required=True, choices=["ERP9", "Prime"])
    parser.add_argument("--drop-round-reply", action="store_true")
    args = parser.parse_args()
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings.local"
    import django
    django.setup()
    from django.conf import settings
    from django.core.management import call_command
    from apps.bmr import tally_sales as t
    from apps.companies.models import Company
    db = settings.DATABASES["default"]
    if not (db["NAME"] == "cmhp_tally_qa3" and db["HOST"] == "127.0.0.1" and settings.DEBUG
            and settings.TALLY_LOCAL_SAMPLE and settings.TALLY_PORT == 9000):
        raise SystemExit("Dedicated local QA database and QA settings required.")
    if list(Company.objects.values_list("code", flat=True)) != ["QA3"]:
        raise SystemExit("A single synthetic QA3 ERP company is required.")
    folder = Path.home() / ("cmhp-qa3-evidence-" + args.edition)
    folder.mkdir(exist_ok=True)
    t.HTTPConnection = capture(folder, args.drop_round_reply)
    t.check_company(COMPANY)
    call_command("runserver", "127.0.0.1:8013", use_reloader=False, use_threading=False)


if __name__ == "__main__":
    main()
