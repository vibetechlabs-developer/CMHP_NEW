"""Validate the saved invoice snapshot consumed by the dispatch gate."""

import re
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP, localcontext
from math import floor
from sys import float_info


_DECIMAL = re.compile(r"[+-]?(?:[0-9]{1,14}(?:\.[0-9]{1,12})?|\.[0-9]{1,12})")
_ZERO = Decimal(0)


def _amount(value):
    # React input fields save decimal text; generated sheets save JSON numbers.
    if type(value) not in (str, int, float):
        return None
    text = str(value).strip()
    return Decimal(text) if _DECIMAL.fullmatch(text) else None


def _optional_amount(value):
    return _ZERO if value is None or value == "" else _amount(value)


def _text(value):
    text = value.strip() if isinstance(value, str) else ""
    return "" if text in ("-", "–", "—") else text


def _invoice_date(value):
    for pattern in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            datetime.strptime(_text(value), pattern)
        except ValueError:
            continue
        return True
    return False


def _editor_round(value):
    # JavaScript Math.round resolves ties toward positive infinity.
    lower = floor(value)
    return lower + (value - lower >= 0.5)


def _editor_round2(value):
    # Match InvoiceViewPage's binary64 arithmetic and Number.EPSILON.
    return _editor_round((value + float_info.epsilon) * 100) / 100


def valid_dispatch_invoice(data):
    """Check the persisted React invoice envelope and its editable sheet fields."""
    if not isinstance(data, dict):
        return False
    sheet = data.get("sheetData")
    number = _text(data.get("invoice_no"))
    if not isinstance(sheet, dict) or not number or _text(sheet.get("invoice_no")) != number:
        return False
    if not _text(sheet.get("company_name")) or not _invoice_date(sheet.get("invoice_date")):
        return False
    if not (_text(sheet.get("consignee_name")) or _text(sheet.get("buyer_name"))):
        return False

    with localcontext() as context:
        context.prec = 64
        return _valid_sheet_total(data, sheet)


def _valid_sheet_total(data, sheet):
    total = _amount(data.get("total"))
    postage = _optional_amount(sheet.get("postage_packing"))
    rounding = _optional_amount(sheet.get("rounding_off_override"))
    lines = sheet.get("lines")
    if (total is None or total <= 0 or postage is None or postage < 0 or rounding is None
            or not isinstance(lines, list) or not lines):
        return False

    raw_total = _ZERO
    taxable_total = cgst_total = sgst_total = 0.0
    has_line = False
    for line in lines:
        if not isinstance(line, dict):
            return False
        description = line.get("description")
        qty, rate = line.get("qty"), line.get("rate")
        cgst = _optional_amount(line.get("cgst_rate"))
        sgst = _optional_amount(line.get("sgst_rate"))
        if cgst is None or sgst is None or not (0 <= cgst <= 100 and 0 <= sgst <= 100):
            return False
        if (
            {"description", "qty", "rate"} <= line.keys()
            and all(value is None or value == "" for value in (description, qty, rate))
        ):
            continue
        qty, rate = _amount(qty), _amount(rate)
        if not _text(description) or qty is None or qty <= 0 or rate is None or rate < 0:
            return False
        has_line = True
        base = qty * rate
        raw_total += base + base * cgst / 100 + base * sgst / 100
        taxable = _editor_round2(float(qty) * float(rate))
        taxable_total = _editor_round2(taxable_total + taxable)
        cgst_total = _editor_round2(cgst_total + _editor_round2(taxable * float(cgst) / 100))
        sgst_total = _editor_round2(sgst_total + _editor_round2(taxable * float(sgst) / 100))

    if not has_line:
        return False
    exact = _editor_round2(taxable_total + float(postage) + _editor_round2(cgst_total + sgst_total))
    override = sheet.get("rounding_off_override")
    round_off = _editor_round2(_editor_round(exact) - exact) if override is None or override == "" else float(rounding)
    if abs(round_off) > 0.5 or (override not in (None, "") and
                               rounding != Decimal(str(_editor_round2(_editor_round(exact) - exact)))):
        return False
    adjusted = exact + round_off
    if adjusted >= 0 and total == _editor_round(_editor_round2(adjusted)):
        return True
    # Production's initial snapshot rounds its aggregate rather than each line.
    return postage == rounding == 0 and total == raw_total.quantize(Decimal(1), rounding=ROUND_HALF_UP)


def matches_order(data, order):
    """Only confirmed order terms can substantiate a shipment invoice."""
    if not valid_dispatch_invoice(data):
        return False
    from collections import Counter
    rows = list(order.lines.all())
    terms = Counter((row.product_id, row.quantity, row.unit_price) for row in rows)
    billed = Counter()
    for line in data["sheetData"]["lines"]:
        if not _text(line.get("description")):
            continue
        # Old editor sheets carry just the name. Never guess between namesakes.
        label = line["description"].strip().casefold()
        candidates = {row.product_id for row in rows
                      if row.product_name_snapshot.strip().casefold() == label}
        product_id = line.get("product_id")
        if product_id is not None:
            candidates = {pk for pk in candidates if str(pk) == str(product_id)}
        if len(candidates) != 1:
            return False
        billed[(candidates.pop(), _amount(line["qty"]), _amount(line["rate"]))] += 1
    return bool(terms) and terms == billed
