"""Read-only statement extraction for the educational workspace."""
import csv
import io
import re
from datetime import date, datetime
from decimal import Decimal
from zipfile import ZipFile

from .invoice_ocr import lock

MAX_ROWS = 500
HEADERS = {
    "date": ("date", "txndate", "transactiondate", "trandate", "valuedate", "postingdate"),
    "description": ("description", "particulars", "narration", "remarks", "details", "transactionremarks"),
    "reference": ("reference", "ref", "refno", "referenceno", "utr", "transactionid", "chequeno", "chqrefno"),
    "debit": ("debit", "withdrawal", "withdrawals", "dr", "debitamount", "withdrawalamt", "withdrawalamount"),
    "credit": ("credit", "deposit", "deposits", "cr", "creditamount", "depositamt", "depositamount"),
    "amount": ("amount", "transactionamount"),
    "direction": ("drcr", "crdr", "type", "debitcredit"),
}


def normalized_date(value):
    if isinstance(value, date):
        return value.isoformat()[:10]
    for pattern in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d-%m-%y",
                    "%d.%m.%Y", "%d-%b-%Y", "%d %b %Y"):
        try:
            return datetime.strptime(str(value).strip(), pattern).date().isoformat()
        except ValueError:
            continue
    raise ValueError("Use an unambiguous date such as 01/04/2026.")


def amount(value):
    text = str(value or "").strip().replace("₹", "").strip()
    if text in ("", "-", "—"):
        return Decimal(0)
    if not re.fullmatch(r"-?(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?:\.\d{1,2})?", text):
        raise ValueError("Check amounts and use up to two decimals.")
    result = Decimal(text.replace(",", ""))
    if abs(result) >= 10**10:
        raise ValueError("Amount outside the supported range.")
    return result


def parse_rows(rows):
    columns = {}
    parsed = []
    for index, row in enumerate(rows, 1):
        if index > MAX_ROWS + 50 or len(row) > 80:
            raise ValueError("Use up to 500 transactions and 80 columns.")
        if not any(str(v or "").strip() for v in row):
            continue
        labels = [re.sub("[^a-z]", "", str(v).lower()) for v in row]
        found = {key: labels.index(name) for key, aliases in HEADERS.items()
                 for name in [next((n for n in aliases if n in labels), None)] if name}
        if {"date", "description"} <= found.keys() and (
                {"debit", "credit"} <= found.keys() or "amount" in found):
            columns = found
            continue
        if not columns:
            continue

        def cell(key):
            pos = columns.get(key, len(row))
            return row[pos] if pos < len(row) and row[pos] is not None else ""

        try:
            day = normalized_date(cell("date"))
            description = str(cell("description")).strip()
            ref = str(cell("reference")).strip()
            if not description or len(description) > 300 or len(ref) > 120:
                raise ValueError("Check description or reference.")
            if "debit" in columns and "credit" in columns:
                debit, credit = amount(cell("debit")), amount(cell("credit"))
                if min(debit, credit) < 0 or bool(debit) == bool(credit):
                    raise ValueError("Provide exactly one withdrawal or deposit.")
                signed = credit - debit
            else:
                signed = amount(cell("amount"))
                if "direction" in columns:
                    direction = str(cell("direction")).strip().lower()
                    if direction in ("dr", "debit", "withdrawal"):
                        signed = -abs(signed)
                    elif direction not in ("cr", "credit", "deposit") or signed < 0:
                        raise ValueError("Check DR/CR direction.")
                if not signed:
                    raise ValueError("Amount must be nonzero.")
            parsed.append(dict(date=day, description=description, reference=ref, amount=f"{signed:.2f}"))
        except ValueError as exc:
            raise ValueError(f"Row {index}: {exc}") from exc
    if not 1 <= len(parsed) <= MAX_ROWS:
        raise ValueError("Use 1–500 rows with Date, Description, Reference, Debit and Credit headings.")
    return parsed


def excel_rows(raw):
    from openpyxl import load_workbook
    with ZipFile(io.BytesIO(raw)) as archive:
        if len(archive.infolist()) > 300 or sum(x.file_size for x in archive.infolist()) > 12_000_000:
            raise ValueError("Workbook too large. Export the statement as CSV.")
    book = load_workbook(io.BytesIO(raw), read_only=True, data_only=False, keep_links=False)
    try:
        if len(book.worksheets) != 1:
            raise ValueError("Use a single statement worksheet.")
        sheet = book.worksheets[0]
        sheet.reset_dimensions()
        for row in sheet.iter_rows():
            if any(c.data_type == "f" for c in row):
                raise ValueError("Export values without formulas.")
            yield [c.value for c in row]
    finally:
        book.close()


def pdf_rows(raw, password):
    import pypdfium2 as pdf
    with lock, pdf.PdfDocument(raw, password=password or None) as doc:
        if not 1 <= len(doc) <= 30:
            raise ValueError("Use a text PDF of up to 30 pages.")
        for page in doc:
            text_page = page.get_textpage()
            if text_page.count_chars() > 60000:
                raise ValueError("PDF page too large.")
            text = text_page.get_text_range()
            for line in text.splitlines():
                if not line.strip():
                    continue
                if "|" in line or "\t" in line:
                    yield re.split(r"[|\t]", line.strip())
                elif "," in line and (line.count(",") >= 3 or line.lower().startswith("date,")):
                    yield next(csv.reader([line]))
                else:
                    yield re.split(r"\s{2,}", line.strip())


def statement(upload, password=""):
    if not upload or not 0 < upload.size <= 5_000_000:
        raise ValueError("Upload a CSV, XLSX or text PDF up to 5 MB.")
    raw = upload.read()
    try:
        if raw.startswith(b"%PDF-"):
            return parse_rows(pdf_rows(raw, password))
        if raw.startswith(b"PK"):
            return parse_rows(excel_rows(raw))
        if upload.name.lower().endswith(".csv"):
            data = raw.decode("utf-8-sig")
            sep = max([",", ";", "\t"], key=lambda c: data[:4096].count(c))
            return parse_rows(csv.reader(io.StringIO(data), delimiter=sep, strict=True))
    except (UnicodeError, csv.Error) as exc:
        raise ValueError("Use UTF-8 CSV with the sample headings.") from exc
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Cannot open statement. Check PDF password or export as CSV.") from exc
    raise ValueError("Use CSV, XLSX or text PDF.")
