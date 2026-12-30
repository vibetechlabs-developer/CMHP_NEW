"""Company-scoped sales accounting bridge. No stock entries or master creation."""
from collections import Counter
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from http.client import HTTPConnection, HTTPException
import logging
from xml.etree import ElementTree as ET

from django.conf import settings

from .dispatch_invoice import valid_dispatch_invoice

logger = logging.getLogger(__name__)


class Blocked(ValueError):
    def __init__(self, message, category="RECONCILIATION_REQUIRED"):
        super().__init__(message)
        self.category = category


class Oversized(Blocked):
    pass


def send(root):
    payload = validate_request_xml(root)
    port = getattr(settings, "TALLY_PORT", 9000)
    if type(port) is not int or not 1 <= port <= 65535:
        raise Blocked("Invalid Tally port.")
    timeout = getattr(settings, "TALLY_REQUEST_TIMEOUT", 30)
    if type(timeout) is not int or not 1 <= timeout <= 120:
        raise Blocked("Invalid Tally request timeout.", "CONNECTION_CONFIGURATION")
    connection = HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        connection.request("POST", "/", payload,
                           {"Content-Type": "text/xml; charset=utf-8"})
        response = connection.getresponse()
        raw = response.read(4_000_001)
        if len(raw) > 4_000_000:
            raise Oversized("Tally export too large. Narrow the reporting period.")
        if response.status != 200:
            raise Blocked("Unexpected Tally HTTP response.", "CONNECTION_FAILED")
        if b"<!" in raw or b"\x00" in raw:
            raise Blocked("Unsupported Tally XML.", "INVALID_XML")
        return ET.fromstring(raw.replace(b"&#4;", b""))
    except TimeoutError as exc:
        raise Blocked("Tally timed out.", "CONNECTION_TIMEOUT") from exc
    except ET.ParseError as exc:
        line, column = exc.position
        logger.error("Tally returned malformed XML at line %s, column %s: %s", line, column, exc)
        raise Blocked(
            f"Invalid Tally XML returned by Tally at line {line}, column {column}: {exc}.",
            "INVALID_XML",
        ) from exc
    except LookupError as exc:
        logger.error("Tally returned XML with an unsupported encoding: %s", exc)
        raise Blocked("Invalid Tally XML encoding returned by Tally.", "INVALID_XML") from exc
    except (OSError, HTTPException) as exc:
        raise Blocked("Cannot read Tally. Check the configured local Tally port or tunnel.", "CONNECTION_FAILED") from exc
    finally:
        connection.close()


def field(parent, key, value):
    ET.SubElement(parent, key).text = str(value)


def validate_request_xml(root):
    """Serialize and validate the complete Tally envelope before network I/O."""
    if not isinstance(root, ET.Element) or root.tag != "ENVELOPE":
        raise Blocked("Invalid Tally XML: expected ENVELOPE root.", "INVALID_XML")
    headers, bodies = root.findall("HEADER"), root.findall("BODY")
    if len(headers) != 1 or len(bodies) != 1 or not headers[0].findtext("TALLYREQUEST"):
        raise Blocked("Invalid Tally XML: ENVELOPE requires one HEADER with TALLYREQUEST and one BODY.", "INVALID_XML")

    # XML 1.0 forbids most control characters even when they occur in text.
    def valid_xml_char(ch):
        code = ord(ch)
        return code in (0x9, 0xA, 0xD) or 0x20 <= code <= 0xD7FF or 0xE000 <= code <= 0xFFFD or 0x10000 <= code <= 0x10FFFF

    def walk(node, path):
        current = f"{path}/{node.tag}"
        for label, value in (("text", node.text), ("tail", node.tail)):
            if value and any(not valid_xml_char(ch) for ch in value):
                message = f"Invalid Tally XML character in {current} ({label})."
                logger.error("Rejected outgoing Tally XML: %s", message)
                raise Blocked(message, "INVALID_XML")
        for index, child in enumerate(node):
            walk(child, f"{current}[{index + 1}]")

    walk(root, "")
    try:
        payload = ET.tostring(root, encoding="utf-8", xml_declaration=True)
        parsed = ET.fromstring(payload)
        if parsed.tag != "ENVELOPE":
            raise ET.ParseError("root element is not ENVELOPE")
        return payload
    except (ET.ParseError, LookupError, ValueError) as exc:
        line, column = getattr(exc, "position", (None, None))
        detail = f" at line {line}, column {column}" if line is not None else ""
        logger.error("Rejected malformed outgoing Tally XML%s: %s", detail, exc)
        raise Blocked(f"Invalid Tally XML{detail}: {exc}.", "INVALID_XML") from exc


def collection(kind, company=None, day=None, period=None):
    xml = ET.fromstring("""<ENVELOPE><HEADER><VERSION>1</VERSION><TALLYREQUEST>Export</TALLYREQUEST>
    <TYPE>Collection</TYPE><ID>CMHPBooks</ID></HEADER><BODY><DESC><STATICVARIABLES>
    <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT></STATICVARIABLES><TDL><TDLMESSAGE>
    <COLLECTION NAME="CMHPBooks"><NATIVEMETHOD>Name,Parent,VoucherTypeName,VoucherNumber,Reference,
    PartyLedgerName,Amount,Date,MasterID,IsCancelled</NATIVEMETHOD></COLLECTION>
    </TDLMESSAGE></TDL></DESC></BODY></ENVELOPE>""")
    if kind == "Ledger":
        xml.find(".//NATIVEMETHOD").text += ",GUID,TaxType,GSTTaxType"
    if kind == "Voucher" and period == (day, day):
        xml.find(".//NATIVEMETHOD").text += ",AllLedgerEntries.LedgerName,AllLedgerEntries.Amount"
    field(xml.find(".//COLLECTION"), "TYPE", kind)
    variables = xml.find(".//STATICVARIABLES")
    if company:
        field(variables, "SVCURRENTCOMPANY", company)
    if day:
        year = day.year - (day.month < 4)
        field(variables, "SVFROMDATE", f"{year}0401")
        field(variables, "SVTODATE", f"{year+1}0331")
        if period:
            for key, value in zip(("SVFROMDATE", "SVTODATE"), period):
                variables.find(key).text = value.strftime("%Y%m%d")
        for key in ("SVFROMDATE", "SVTODATE"):
            variables.find(key).set("TYPE", "Date")
    result = send(xml)
    rows = result.find(".//COLLECTION")
    if rows is None or result.findtext(".//STATUS") != "1":
        raise Blocked("Tally did not confirm the export.")
    return list(rows)


def check_company(expected):
    rows = collection("Company")
    if not expected:
        raise Blocked("Tally answered. Configure this ERP company before posting.")
    if [row.get("NAME") or row.findtext("NAME") for row in rows] != [expected]:
        raise Blocked("Open only the mapped company in Tally and check again.", "COMPANY_NOT_FOUND")


def money(value):
    return Decimal(str(value or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def invoice(data, customer, config):
    if not valid_dispatch_invoice(data):
        raise Blocked("Invalid issued invoice or total.")
    sheet = data["sheetData"]
    if ((sheet.get("consignee_name") or "").strip() != customer
            or (sheet.get("buyer_name") or "").strip() not in ("", customer)):
        raise Blocked("Customer differs from the order. Check the billing party.")
    day = sheet["invoice_date"].strip().replace(".", "/")
    day = datetime.strptime(day, "%d/%m/%Y").date() if "/" in day else date.fromisoformat(day)
    sales = cgst = sgst = Decimal(0)
    for row in sheet["lines"]:
        if not row.get("description"):
            continue
        if any(Decimal(str(row.get(k) or 0)) for k in ("igst_rate", "discount", "cess_rate")):
            raise Blocked("IGST, discounts and cess require separate mapping.")
        base = money(Decimal(str(row["qty"])) * Decimal(str(row["rate"])))
        if Decimal(str(row.get("cgst_rate") or 0)) != Decimal(str(row.get("sgst_rate") or 0)):
            raise Blocked("Check CGST and SGST rates on each invoice line.")
        sales += base
        cgst += money(base * Decimal(str(row.get("cgst_rate") or 0)) / 100)
        sgst += money(base * Decimal(str(row.get("sgst_rate") or 0)) / 100)
    if any(Decimal(str(sheet.get(k) or 0)) for k in ("igst", "igst_rate", "freight_amount", "discount", "cess")):
        raise Blocked("Unsupported charges. Review invoice before exporting.")
    packing = money(sheet.get("postage_packing"))
    total = money(data["total"])
    rounding = total - sales - cgst - sgst - packing
    if abs(rounding) > Decimal("0.50") or sales <= 0 or cgst != sgst:
        raise Blocked("Reconcile tax, rounding and sales totals.")
    amounts = {"sales": sales, "cgst": cgst, "sgst": sgst, "packing": packing, "rounding": rounding}
    entries = [{"ledger": customer, "amount": str(-total), "role": "party"}]
    for role, amount in amounts.items():
        if not amount:
            continue
        ledger = config.get(role, "").strip()
        if not ledger:
            raise Blocked(f"Map the {role} ledger before posting.")
        entries.append({"ledger": ledger, "amount": str(amount), "role": role})
    if len({entry["ledger"].casefold() for entry in entries}) != len(entries):
        raise Blocked("Each accounting role needs its own ledger.")
    return {"company": config["company"], "reference": data["invoice_no"].strip(),
            "date": day.isoformat(), "party": customer, "total": str(total), "entries": entries,
            **({"ledger_guids": config["ledger_guids"]} if config.get("ledger_guids") else {})}


def voucher_rows(company, day):
    year = day.year - (day.month < 4)
    first, last = date(year, 4, 1), date(year + 1, 3, 31)

    def read(start, end, depth):
        try:
            return collection("Voucher", company, day, (start, end) if depth else None)
        except Oversized:
            if depth >= 4:
                raise
            middle = start + (end - start) // 2
            from datetime import timedelta
            return read(start, middle, depth + 1) + read(middle + timedelta(days=1), end, depth + 1)
    return read(first, last, 0)


def find_existing(bill, *, details=False):
    day = date.fromisoformat(bill["date"])
    rows = (collection("Voucher", bill["company"], day, (day, day))
            if details else voucher_rows(bill["company"], day))
    reference = bill["reference"].casefold()
    found = []
    for row in rows:
        if not row.findtext("VOUCHERTYPENAME"):
            raise Blocked("Incomplete Tally voucher list.")
        if row.findtext("VOUCHERTYPENAME").strip().casefold() != bill.get("kind", "Sales").casefold():
            continue
        if bill.get("kind") == "Purchase":
            supplier = (row.findtext("PARTYLEDGERNAME") or "").strip()
            if not supplier and reference == (row.findtext("REFERENCE") or "").strip().casefold():
                raise Blocked("Cannot verify supplier for this reference.")
            if supplier.casefold() != bill["party"].strip().casefold():
                continue
        if reference in [(row.findtext(k) or "").strip().casefold() for k in ("REFERENCE", "VOUCHERNUMBER")]:
            found.append(row)
    return found


def preflight(bill):
    check_company(bill["company"])
    masters = {}
    for row in collection("Ledger", bill["company"]):
        name = row.get("NAME") or row.findtext("NAME")
        key = name.strip().casefold() if name else ""
        if not key:
            continue
        if key in masters:
            raise Blocked("Ambiguous ledger identity.", "LEDGER_NOT_FOUND")
        masters[key] = row
    groups = {"party": "Sundry Creditors" if bill.get("kind") == "Purchase" else "Sundry Debtors",
              "sales": "Sales Accounts", "purchase": "Purchase Accounts",
              **{k: "Duties & Taxes" for k in ("cgst", "sgst", "igst", "input_cgst", "input_sgst", "input_igst")}}
    groups["packing"] = ("Indirect Incomes", "Sales Accounts", "Direct Incomes")
    groups["rounding"] = ("Indirect Expenses", "Indirect Incomes")
    if bill.get("kind") in ("Receipt", "Payment", "Contra"):
        groups["bank"] = "Bank Accounts"
        groups["party"] = {
            "Receipt": ("Sundry Debtors", "Direct Incomes", "Indirect Incomes"),
            "Payment": ("Sundry Creditors", "Direct Expenses", "Indirect Expenses"),
            "Contra": ("Bank Accounts", "Cash-in-Hand"),
        }[bill["kind"]]
    for entry in bill["entries"]:
        name, role = entry["ledger"], entry["role"]
        row = masters.get(name.strip().casefold())
        allowed = groups.get(role, ())
        if isinstance(allowed, str):
            allowed = (allowed,)
        parent = (row.findtext("PARENT") or "").strip().casefold() if row is not None else ""
        allowed_folded = {group.casefold() for group in allowed}
        if row is None:
            raise Blocked(f"Tally did not return ledger '{name}' for role '{role}'.", "LEDGER_NOT_FOUND")
        if parent not in allowed_folded and "ledger_guids" in bill:
            groups_by_name = {(g.get("NAME") or g.findtext("NAME") or "").casefold():
                              (g.findtext("PARENT") or "").casefold()
                              for g in collection("Group", bill["company"])}
            seen = set()
            while parent and parent not in seen and parent not in allowed_folded:
                seen.add(parent)
                parent = groups_by_name.get(parent, "")
        if parent not in allowed_folded:
            actual = row.findtext("PARENT") or "(blank parent)"
            expected = ", ".join(allowed)
            raise Blocked(
                f"Ledger '{name}' for role '{role}' is under '{actual}'; expected {expected}.",
                "LEDGER_NOT_FOUND",
            )
        if role != "party" and "ledger_guids" in bill:
            expected = bill["ledger_guids"].get(role)
            if expected and row.findtext("GUID") != expected:
                raise Blocked(f"Ledger identity changed for {role}. Refresh Tally Settings.", "LEDGER_NOT_FOUND")
            head = {"cgst": "central tax", "sgst": "state tax", "igst": "integrated tax"}.get(
                role.removeprefix("input_"))
            if head and ((row.findtext("TAXTYPE") or "").casefold() != "gst" or
                         (row.findtext("GSTTAXTYPE") or "").casefold() != head):
                raise Blocked(f"GST ledger type changed for {role}.", "LEDGER_NOT_FOUND")
        if "masters" in bill:
            tax = {"cgst": "Central Tax", "sgst": "State Tax"}.get(role)
            if (row.findtext("GUID") != bill["masters"][role] or
                    (tax and ((row.findtext("TAXTYPE") or "").strip().casefold() != "gst" or
                              (row.findtext("GSTTAXTYPE") or "").strip().casefold() != tax.casefold()))):
                raise Blocked("Ledger identity or tax type changed.", "LEDGER_NOT_FOUND")
    if find_existing(bill):
        raise Blocked("This reference already exists in Tally. Check Day Book.", "DUPLICATE_REFERENCE")


def voucher(bill):
    root = ET.fromstring("""<ENVELOPE><HEADER><TALLYREQUEST>Import Data</TALLYREQUEST></HEADER>
    <BODY><IMPORTDATA><REQUESTDESC><REPORTNAME>Vouchers</REPORTNAME><STATICVARIABLES/>
    </REQUESTDESC><REQUESTDATA><TALLYMESSAGE/></REQUESTDATA></IMPORTDATA></BODY></ENVELOPE>""")
    field(root.find(".//STATICVARIABLES"), "SVCURRENTCOMPANY", bill["company"])
    kind = bill.get("kind", "Sales")
    v = ET.SubElement(root.find(".//TALLYMESSAGE"), "VOUCHER", ACTION="Create",
                      VCHTYPE=kind, OBJVIEW="Accounting Voucher View")
    field(v, "DATE", bill["date"].replace("-", ""))
    field(v, "VOUCHERTYPENAME", kind)
    field(v, "REFERENCE", bill["reference"])
    if "sample" in bill:
        field(v, "NARRATION", f"TEST ONLY - TEST PRODUCT 001: {bill['sample']['qty']} NOS x {bill['sample']['rate']} INR")
    if "narration" in bill:
        field(v, "NARRATION", bill["narration"])
    field(v, "PARTYLEDGERNAME", bill["party"])
    field(v, "PERSISTEDVIEW", "Accounting Voucher View")
    field(v, "ISINVOICE", "No")
    for entry in bill["entries"]:
        line = ET.SubElement(v, "ALLLEDGERENTRIES.LIST")
        field(line, "LEDGERNAME", entry["ledger"])
        field(line, "ISDEEMEDPOSITIVE", "Yes" if Decimal(entry["amount"]) < 0 else "No")
        field(line, "ISPARTYLEDGER", "Yes" if entry["role"] == "party" else "No")
        field(line, "AMOUNT", entry["amount"])
    return root


def publish(bill):
    check_company(bill["company"])
    response = send(voucher(bill))
    if response.findtext(".//CREATED") == "0" and response.find(".//LINEERROR") is not None:
        raise Blocked("Tally rejected the voucher.", "VOUCHER_REJECTED")
    if (response.findtext(".//CREATED") != "1" or response.findtext(".//ERRORS") != "0"
            or response.find(".//LINEERROR") is not None
            or any(node.text != "1" for node in response.findall(".//STATUS"))
            or any(node.text != "0" for key in ("ALTERED", "DELETED", "IGNORED", "CANCELLED", "EXCEPTIONS")
                   for node in response.findall(".//" + key))):
        raise Blocked("Import not confirmed.")
    try:
        return verify_existing(bill)
    except Blocked as exc:
        raise Blocked("Unable to verify voucher.", "VERIFICATION_FAILED") from exc


def verify_existing(bill):
    check_company(bill["company"])
    rows = find_existing(bill)
    if len(rows) != 1:
        raise Blocked("No unique fiscal year match. Review Day Book.")
    rows = find_existing(bill, details=True)
    if len(rows) != 1:
        raise Blocked("No unique voucher found. Check Day Book before retrying.")
    row = rows[0]
    party_total = Decimal(bill["total"]) * (1 if bill.get("kind") == "Purchase" else -1)
    if bill.get("kind") in ("Receipt", "Payment", "Contra"):
        party_total = Decimal(bill["entries"][0]["amount"])
    if (row.findtext("PARTYLEDGERNAME") != bill["party"]
            or row.findtext("DATE") != bill["date"].replace("-", "")
            or row.findtext("REFERENCE") != bill["reference"]
            or row.findtext("ISCANCELLED", "").strip().casefold() != "no"
            or money(row.findtext("AMOUNT")) != party_total
            or not row.findtext("VOUCHERNUMBER", "").strip()):
        raise Blocked("Voucher details do not match.")
    lines = row.findall("ALLLEDGERENTRIES.LIST") + row.findall("LEDGERENTRIES.LIST")
    if not bill.get("entries") or not lines or any(not x.findtext("AMOUNT") for x in lines):
        raise Blocked("Missing ledger evidence. Review Day Book.")
    expected = Counter((x["ledger"], Decimal(x["amount"])) for x in bill["entries"])
    actual = Counter((x.findtext("LEDGERNAME"), Decimal(x.findtext("AMOUNT"))) for x in lines)
    if expected != actual:
        raise Blocked("Voucher ledger allocations do not match.")
    return row.findtext("VOUCHERNUMBER")
