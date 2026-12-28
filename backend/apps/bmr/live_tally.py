"""Read-only Tally exports for the live reporting page."""
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from xml.etree import ElementTree as ET

from django.conf import settings

from . import tally_sales as tally

FIELDS = {
    "Company": "Name,MailingName,StateName,CountryName,GSTIN,GUID",
    "Group": "Name,Parent,PrimaryGroup,GUID",
    "Voucher Type": "Name,Parent,GUID",
    "Ledger": "Name,Parent,OpeningBalance,ClosingBalance,GSTIN,GUID,TaxType,GSTTaxType",
    "Voucher": "Date,MasterID,GUID,VoucherTypeName,VoucherNumber,Reference,PartyLedgerName,Amount,IsCancelled",
}


def export(kind, company=None, day=None, master_id=None, entries=False, period=None):
    """Build only Export/Collection envelopes. No caller-supplied TDL is accepted."""
    if not (isinstance(company, str) and company.strip()) and not (kind == "Company" and company is None):
        raise ValueError("A Tally company name is required.")
    if getattr(settings, "TALLY_PORT", 9000) != 9000:
        raise tally.Blocked("Live Tally requires the local production endpoint on port 9000.", "CONNECTION_CONFIGURATION")
    if kind not in FIELDS or (day is not None and (kind != "Voucher" or type(day) is not date)):
        raise ValueError("Invalid export.")
    if kind == "Voucher" and day is None:
        raise ValueError("A voucher date is required.")
    if master_id is not None and (kind != "Voucher" or type(master_id) is not int or master_id < 1):
        raise ValueError("Invalid voucher ID.")
    if entries and kind != "Voucher":
        raise ValueError("Voucher export required.")
    if period is not None and (kind not in ("Ledger", "Voucher") or len(period) != 2
                               or any(type(d) is not date for d in period) or period[0] > period[1]):
        raise ValueError("Invalid ledger period.")
    if kind == "Voucher" and period and period[0] != day:
        raise ValueError("Voucher period must start on the supplied day.")
    root = ET.fromstring("""<ENVELOPE><HEADER><VERSION>1</VERSION>
      <TALLYREQUEST>Export</TALLYREQUEST><TYPE>Collection</TYPE><ID>CMHPLiveRead</ID>
      </HEADER><BODY><DESC><STATICVARIABLES><SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
      </STATICVARIABLES><TDL><TDLMESSAGE><COLLECTION NAME="CMHPLiveRead"/>
      </TDLMESSAGE></TDL></DESC></BODY></ENVELOPE>""")
    variables = root.find(".//STATICVARIABLES")
    if company:
        tally.field(variables, "SVCURRENTCOMPANY", company)
    coll = root.find(".//COLLECTION")
    tally.field(coll, "TYPE", kind)
    methods = "Name" if kind == "Company" and company is None else FIELDS[kind]
    tally.field(coll, "NATIVEMETHOD", methods + (",Narration,AllLedgerEntries.LedgerName,AllLedgerEntries.Amount,AllLedgerEntries.IsDeemedPositive" if entries else ""))
    tdl = root.find(".//TDLMESSAGE")
    if period:
        for key, value in zip(("SVFROMDATE", "SVTODATE"), period):
            ET.SubElement(variables, key, TYPE="Date").text = value.strftime("%Y%m%d")
    if day:
        if not period:
            for key in ("SVFROMDATE", "SVTODATE"):
                ET.SubElement(variables, key, TYPE="Date").text = day.strftime("%Y%m%d")
        else:
            for key in ("SVFROMDATE", "SVTODATE"):
                variables.find(key).set("TYPE", "Date")
        tally.field(coll, "FILTER", "CMHPLiveDay")
        formula = "$Date >= ##SVFromDate AND $Date <= ##SVToDate"
        if master_id is not None:
            formula += f" AND $MasterID = {master_id}"
        ET.SubElement(tdl, "SYSTEM", TYPE="Formulae", NAME="CMHPLiveDay").text = formula
    result = tally.send(root)
    rows = result.find(".//COLLECTION")
    if rows is None or result.findtext(".//STATUS") != "1":
        raise tally.Blocked("Tally did not confirm the export.", "EXPORT_FAILED")
    return list(rows)


def value(row, key):
    return row.get(key.upper()) or row.findtext(key.upper()) or ""


def verify_company(expected):
    if not isinstance(expected, str) or not expected.strip():
        raise tally.Blocked("The ERP company has no Tally company name configured.", "COMPANY_MISMATCH")
    rows = export("Company")
    if len(rows) != 1 or value(rows[0], "Name") != expected:
        raise tally.Blocked(f"Open only {expected} in Tally ERP 9, then refresh.", "COMPANY_NOT_FOUND")
    rows = export("Company", expected)
    if len(rows) != 1 or value(rows[0], "Name") != expected:
        raise tally.Blocked(f"Tally did not confirm {expected}.", "COMPANY_NOT_FOUND")
    return {key: value(rows[0], key) for key in ("Name", "MailingName", "StateName", "CountryName", "GSTIN")}


def voucher_date(raw):
    try:
        if len(raw) == 8 and raw.isdigit():
            return date(int(raw[:4]), int(raw[4:6]), int(raw[6:])).isoformat()
        return date.fromisoformat(raw).isoformat()
    except (ValueError, TypeError):
        return ""


def master_id_value(row):
    raw = value(row, "MasterID").strip()
    if not raw or any(ch not in "0123456789" for ch in raw):
        return ""
    return raw.lstrip("0")


def voucher_row(row):
    return {"date": voucher_date(value(row, "Date")), "id": master_id_value(row),
            "type": value(row, "VoucherTypeName"), "number": value(row, "VoucherNumber"),
            "reference": value(row, "Reference"), "party": value(row, "PartyLedgerName"),
            "amount": value(row, "Amount"), "cancelled": value(row, "IsCancelled")}


def voucher_day(company, day):
    rows = [voucher_row(row) for row in export("Voucher", company, day)]
    # Never return records outside the requested day even if Tally ignores a filter.
    return [row for row in rows if row["date"] == day.isoformat()]


def voucher_detail(company, day, master_id):
    rows = export("Voucher", company, day, master_id, entries=True)
    matches = [row for row in rows if master_id_value(row) == str(master_id)
               and voucher_date(value(row, "Date")) == day.isoformat()]
    if len(matches) != 1:
        raise tally.Blocked("Voucher not found for this date.", "VOUCHER_NOT_FOUND")
    row = matches[0]
    entries = [{"ledger": value(entry, "LedgerName"), "amount": value(entry, "Amount"),
                "deemed_positive": value(entry, "IsDeemedPositive")}
               for entry in row.findall(".//ALLLEDGERENTRIES.LIST")]
    return dict(voucher_row(row), narration=value(row, "Narration"), entries=entries)


def voucher_base_type(name, types):
    seen = set()
    while name and name not in seen:
        if name.casefold() in ("sales", "purchase"):
            return name.casefold()
        seen.add(name)
        name = types.get(name, "")
    return ""


def decimal_amount(raw):
    try:
        amount = Decimal(raw)
        return amount if amount.is_finite() else None
    except (InvalidOperation, TypeError, ValueError):
        return None


def ledger_catalog(company):
    catalog = {}
    for row in export("Ledger", company):
        name = value(row, "Name")
        if not name or name in catalog:
            raise tally.Blocked("Tally returned ambiguous ledger identities.", "EXPORT_FAILED")
        catalog[name] = {"parent": value(row, "Parent"), "guid": value(row, "GUID"),
                         "tax_type": value(row, "TaxType"), "gst_tax_type": value(row, "GSTTaxType")}
    return catalog


def voucher_entries(row):
    nodes = row.findall(".//ALLLEDGERENTRIES.LIST") or row.findall(".//LEDGERENTRIES.LIST")
    return [{"ledger": value(n, "LedgerName"), "amount": value(n, "Amount"),
             "deemed_positive": value(n, "IsDeemedPositive")} for n in nodes]


def voucher_summary(row, catalog, groups, kind=None):
    result = voucher_row(row)
    entries = voucher_entries(row)
    kind = (kind or result["type"]).casefold()
    def root(name):
        seen = set()
        parent = catalog.get(name, {}).get("parent", "")
        while parent and parent not in seen:
            if parent.casefold() in ("sales accounts", "purchase accounts", "duties & taxes"):
                return parent.casefold()
            seen.add(parent)
            parent = groups.get(parent, "")
        return ""
    accounting = "sales accounts" if kind == "sales" else "purchase accounts"
    taxable = []
    taxes = []
    complete = bool(entries)
    for entry in entries:
        name = entry["ledger"]
        amount = decimal_amount(entry["amount"])
        if not name or amount is None or name not in catalog:
            complete = False
            continue
        group = root(name)
        if group == accounting:
            taxable.append((name, amount))
        elif group == "duties & taxes":
            # Only explicitly identified GST duty heads are included.
            tax_type = catalog[name].get("tax_type", "").casefold()
            gst_type = catalog[name].get("gst_tax_type", "").casefold()
            if tax_type == "gst" and gst_type in ("central tax", "state tax", "integrated tax"):
                taxes.append(amount)
            else:
                complete = False
    result.update(ledger=", ".join(dict.fromkeys(n for n, _ in taxable)),
                  taxable=(str(abs(sum((a for _, a in taxable), Decimal(0)))) if complete and taxable else None),
                  gst=str(abs(sum(taxes, Decimal(0)))) if complete else None,
                  total=str(abs(decimal_amount(result["amount"]))) if decimal_amount(result["amount"]) is not None else None)
    return result


def voucher_report(company, kind, start, end):
    if kind not in ("Sales", "Purchase") or start > end or (end - start).days > 365:
        raise ValueError("Invalid voucher report period.")
    catalog = ledger_catalog(company)
    groups = {value(r, "Name"): value(r, "Parent") for r in export("Group", company)}
    types = {value(r, "Name"): value(r, "Parent") for r in export("Voucher Type", company)}
    def read(first, last):
        try:
            return export("Voucher", company, first, entries=True, period=(first, last))
        except tally.Oversized:
            if first == last:
                raise
            middle = first + (last - first) // 2
            return read(first, middle) + read(middle + timedelta(days=1), last)
    rows = []
    seen = set()
    for row in read(start, end):
        item = voucher_row(row)
        if voucher_base_type(item["type"], types) != kind.casefold() or not item["date"]:
            continue
        if not start.isoformat() <= item["date"] <= end.isoformat():
            continue
        if not item["id"] or item["id"] in seen:
            raise tally.Blocked("Tally returned missing or duplicate voucher IDs.", "EXPORT_FAILED")
        seen.add(item["id"])
        rows.append(voucher_summary(row, catalog, groups, kind))
    return sorted(rows, key=lambda r: (r["date"], r["number"], r["id"]), reverse=True)
