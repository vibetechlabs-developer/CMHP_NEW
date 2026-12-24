"""Read-only Tally exports for the live reporting page."""
from datetime import date
from xml.etree import ElementTree as ET

from django.conf import settings

from . import tally_sales as tally

FIELDS = {
    "Company": "Name,MailingName,StateName,CountryName,GSTIN,GUID",
    "Group": "Name,Parent,PrimaryGroup,GUID",
    "Ledger": "Name,Parent,OpeningBalance,ClosingBalance,GSTIN,GUID",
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
    if entries and (kind != "Voucher" or master_id is None):
        raise ValueError("Voucher ID required.")
    if period is not None and (kind != "Ledger" or len(period) != 2
                               or any(type(d) is not date for d in period) or period[0] > period[1]):
        raise ValueError("Invalid ledger period.")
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
        for key in ("SVFROMDATE", "SVTODATE"):
            ET.SubElement(variables, key, TYPE="Date").text = day.strftime("%Y%m%d")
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
