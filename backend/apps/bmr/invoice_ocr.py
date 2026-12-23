import base64
import io
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from functools import lru_cache
from threading import Lock

lock = Lock()

MAX_UPLOAD_BYTES = 12 * 1024 * 1024
MAX_PDF_PAGES = 10
MAX_IMAGE_PIXELS = 20_000_000

KNOWN_UNITS = {
    "NOS", "NO", "PCS", "PC", "TAB", "TABS", "CAP", "CAPS",
    "STRIP", "STRIPS", "BOX", "BOXES", "BOTTLE", "BTL", "VIAL", "AMP",
    "PACK", "PKT", "KG", "KGS", "GM", "GMS", "MG", "ML", "L", "LTR",
}

SUMMARY_LINE_RE = re.compile(
    r"^(?:sub\s*total|subtotal|grand\s*total|total\s*(?:amount|qty|quantity|tax|gst|value)|"
    r"taxable\s*(?:value|amount)|net\s*(?:amount|payable)|round\s*off|rounding|"
    r"cgst|sgst|igst|utgst|cess|discount|amount\s*in\s*words|terms|bank|ifsc|a/c|account|page\s+\d+)\b",
    re.I,
)

CONTACT_CUT_RE = re.compile(
    r"(?:\s{2,}|\s*[|,;]\s*|\s+)(?:ph(?:one)?|mob(?:ile)?|tel(?:ephone)?|cell|contact|"
    r"fax|e-?mail|mail|gstin|gst\s*no\.?|pan|dl\s*no\.?|drug\s*lic(?:ence)?|state\s*code|pin)\b.*$",
    re.I,
)
TRAILING_PHONE_RE = re.compile(r"(?:\s*(?:\+?\d[\d\s\-()]{6,}\d))\s*$")
GSTIN_RE = re.compile(r"\b([0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z])\b")
EXPIRY_TOKEN_RE = re.compile(r"^(?:(?:0[1-9]|1[0-2])[/-](?:20)?\d{2}|20\d{2}-(?:0[1-9]|1[0-2]))$")
HSN_TOKEN_RE = re.compile(r"^\d{4}(?:\d{2})?(?:\d{2})?$")
BATCH_TOKEN_RE = re.compile(
    r"^(?:(?:BCH|BAT|LOT)[A-Z0-9\-/]{2,16}|(?=.*[A-Z])(?=.*\d)[A-Z0-9][A-Z0-9\-/]{2,19})$",
    re.I,
)


@lru_cache(maxsize=1)
def engine():
    from rapidocr_onnxruntime import RapidOCR
    return RapidOCR()


def _confidence_level(score):
    if score is None:
        return "low"
    if score >= 0.85:
        return "high"
    if score >= 0.65:
        return "medium"
    return "low"


def _clean_party_name(raw):
    if not raw:
        return "", False
    cleaned = CONTACT_CUT_RE.split(raw, maxsplit=1)[0]
    stripped_phone = False
    m = TRAILING_PHONE_RE.search(cleaned)
    if m:
        cleaned = cleaned[:m.start()]
        stripped_phone = True
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" :,-.;|")
    if len(cleaned) != len(raw.strip()):
        stripped_phone = True
    if cleaned and not re.search(r"\s", cleaned):
        for suffix in (
            "PRIVATELIMITED", "PRIVATE LIMITED", "PVTLTD", "PVT LTD", "LIMITED", "ENTERPRISES",
            "ENTERPRISE", "INDUSTRIES", "INDUSTRY", "PHARMACEUTICALS", "PHARMA", "CHEMICALS",
            "CHEMICAL", "TRADERS", "TRADING", "SOLUTIONS", "SOLUTION",
        ):
            compact_suffix = re.sub(r"[^A-Z]", "", suffix.upper())
            compact_name = re.sub(r"[^A-Z]", "", cleaned.upper())
            if compact_name.endswith(compact_suffix) and len(compact_name) > len(compact_suffix):
                prefix = cleaned[:len(cleaned) - len(suffix)] if len(suffix) <= len(cleaned) else ""
                if not prefix:
                    prefix_len = len(compact_name) - len(compact_suffix)
                    prefix = cleaned[:prefix_len]
                cleaned_suffix = {
                    "PRIVATELIMITED": "PRIVATE LIMITED",
                    "PVTLTD": "PVT LTD",
                    "PVTLIMITED": "PVT LIMITED",
                }.get(compact_suffix, suffix)
                cleaned = f"{prefix.rstrip('& ')} {cleaned_suffix}".strip()
                break
    return cleaned[:120], stripped_phone


def _parse_date(raw):
    if not raw:
        return ""
    candidate = re.sub(r"\s+", " ", raw.strip())
    # Native PDF text may put the next table field on the same line without
    # the wide column gap that OCR layouts normally preserve.
    date_match = re.search(r"\b(\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}-\d{2}-\d{2})\b", candidate)
    if date_match:
        candidate = date_match.group(1)
    candidate = re.split(r"\s{2,}|(?:\s+(?:inv|bill|ref|gstin|party|supplier|buyer))", candidate, maxsplit=1, flags=re.I)[0]
    candidate = candidate.strip(" :,-.")
    normalized = candidate.replace("/", "-").replace(".", "-")
    normalized = re.sub(r"\s*-\s*", "-", normalized)
    for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%d-%m-%y", "%d-%b-%Y", "%d-%B-%Y", "%d-%b-%y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(normalized, fmt).date().isoformat()
        except ValueError:
            continue
    return ""


def _to_decimal(text):
    try:
        return Decimal(str(text).replace(",", "").strip())
    except (InvalidOperation, ValueError):
        return None


def _fmt_decimal(val):
    if val == val.to_integral():
        return str(val.quantize(Decimal("1")))
    text = format(val, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def _reconstruct_page_rows(image):
    import numpy as np

    image.thumbnail((2100, 2100))
    pixels = np.asarray(image.convert("RGB"))[:, :, ::-1].copy()
    boxes, _ = engine()(pixels)
    # Re-read merged item columns only where the scan has real gutters.
    for entry in (boxes or [])[:150]:
        box, word, _ = entry
        if "%" not in word or len(word) < 10:
            continue
        x, y = np.maximum(np.min(box, axis=0).astype(int), 0)
        end, bottom = np.max(box, axis=0).astype(int)
        crop = pixels[y:bottom, x:end]
        ink = np.flatnonzero((crop.mean(axis=2) < 155).any(axis=0))
        if not len(ink):
            continue
        parts = np.split(ink, np.where(np.diff(ink) > max(5, len(crop) * 0.43))[0] + 1)
        if 5 <= len(parts) <= 12:
            first = np.concatenate(parts[:-4])
            words = np.split(first, np.where(np.diff(first) > max(5, len(crop) * 0.22))[0] + 1)
            if len(words) <= 8:
                parts = words + parts[-4:]
            pieces = []
            for part in parts:
                tile = crop[:, max(0, part[0] - 4):part[-1] + 5]
                result, _ = engine()(tile, use_det=False, use_cls=False)
                if result:
                    pieces.append(result[0][0])
            if len(pieces) == len(parts):
                entry[1] = " ".join(pieces)

    rows = []
    for box, word, score in sorted(boxes or [], key=lambda b: (b[0][0][1] + b[0][2][1]) / 2):
        y = (box[0][1] + box[2][1]) / 2
        h = max(8.0, abs(box[2][1] - box[0][1]))
        if not rows or abs(y - rows[-1][0]) > h * 0.55:
            rows.append((y, h, []))
        rows[-1][2].append((box[0][0], box[1][0], word, float(score) if score is not None else 0.0))

    lines = []
    scores = []
    for _, h, cells in rows:
        ordered = sorted(cells, key=lambda c: c[0])
        parts = []
        prev_end = None
        for x_start, x_end, word, score in ordered:
            scores.append(score)
            if prev_end is not None:
                gap = x_start - prev_end
                parts.append("   " if gap > max(14.0, h * 2.2) else " ")
            parts.append(word)
            prev_end = max(prev_end or x_end, x_end)
        lines.append("".join(parts))
    return "\n".join(lines), scores


def _encode_preview_jpeg(image):
    preview = image.copy()
    preview.thumbnail((900, 1200))
    buf = io.BytesIO()
    preview.convert("RGB").save(buf, format="JPEG", quality=75)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _blank_page(image):
    """Avoid OCR-ing empty appended PDF pages or lowering confidence for them."""
    from PIL import ImageStat

    sample = image.convert("L")
    sample.thumbnail((500, 500))
    stats = ImageStat.Stat(sample)
    dark_pixels = sum(sample.histogram()[:240])
    pixel_count = sample.width * sample.height
    return pixel_count > 0 and dark_pixels / pixel_count < 0.001 and stats.stddev[0] < 4


def _parse_item_line(line):
    clean = re.sub(r"[₹]", " ", line).strip()
    if not clean or SUMMARY_LINE_RE.match(clean):
        return None
    # Fast path for standard 5-column printed format: NAME QTY [UNIT] RATE GST% AMOUNT
    simple = re.fullmatch(
        r"(.+?)\s+([\d,]+(?:\.\d{1,2})?)\s+(?:([A-Za-z]{1,8})\s+)?([\d,]+(?:\.\d{1,2})?)\s+([\d.]+)%\s+[\d,]+(?:\.\d{1,2})?",
        clean,
        re.I,
    )
    if simple:
        name, qty, unit, rate, gst = simple.groups()
        name_tail = name.split()[-2:]
        has_pharma_meta = any(EXPIRY_TOKEN_RE.match(t) or BATCH_TOKEN_RE.match(t) for t in name_tail)
        if re.search(r"[A-Za-z]{2,}", name) and not has_pharma_meta:
            item = {
                "name": re.sub(r"\s+", " ", name).strip(" -|"),
                "qty": qty.replace(",", ""),
                "rate": rate.replace(",", ""),
                "gst": gst,
            }
            if unit:
                item["unit"] = unit.upper()
            return item

    # Token-based parser for richer pharma rows (HSN, Batch, Expiry, Qty, Unit, Rate, Disc%, CGST/SGST/GST%, Amount)
    tokens = clean.split()
    if len(tokens) < 4:
        return None

    # Walk from right to left collecting billing columns (stopping at Batch/Expiry boundary)
    trailing = []
    idx = len(tokens) - 1
    seen_boundary = False
    while idx >= 1:
        tok = tokens[idx].strip(",")
        is_exp = bool(EXPIRY_TOKEN_RE.match(tok))
        is_batch = len(trailing) >= 3 and BATCH_TOKEN_RE.match(tok) and not any(t.startswith("BATCH:") for t in trailing)
        if is_exp:
            trailing.append(tok)
            seen_boundary = True
            idx -= 1
            continue
        if is_batch:
            trailing.append("BATCH:" + tok)
            seen_boundary = True
            idx -= 1
            continue
        if seen_boundary:
            break
        is_pct = tok.endswith("%") and _to_decimal(tok[:-1]) is not None
        is_num = _to_decimal(tok) is not None
        is_unit = tok.upper() in KNOWN_UNITS
        if is_pct or is_num or is_unit:
            trailing.append(tok)
            idx -= 1
            continue
        break

    if len(trailing) < 3 or idx < 0:
        return None

    name_tokens = tokens[: idx + 1]
    # Strip optional leading serial number (e.g., "1." or "1")
    if len(name_tokens) > 1 and re.fullmatch(r"\d{1,3}\.?", name_tokens[0]):
        name_tokens = name_tokens[1:]
    # Check if an HSN code sits at the end of name_tokens
    hsn = ""
    if len(name_tokens) > 1 and HSN_TOKEN_RE.match(name_tokens[-1]):
        hsn = name_tokens.pop()

    name = " ".join(name_tokens).strip(" -|")
    if not re.search(r"[A-Za-z]{2,}", name) or SUMMARY_LINE_RE.match(name):
        return None

    right = list(reversed(trailing))
    batch = ""
    expiry = ""
    unit = ""
    pcts = []
    nums = []
    for tok in right:
        if tok.startswith("BATCH:"):
            batch = tok[6:]
        elif EXPIRY_TOKEN_RE.match(tok):
            expiry = tok
        elif tok.upper() in KNOWN_UNITS:
            unit = tok.upper()
        elif tok.endswith("%"):
            val = _to_decimal(tok[:-1])
            if val is not None:
                pcts.append(val)
        else:
            val = _to_decimal(tok)
            if val is not None:
                # If a 4/6/8-digit integer sits before qty/rate/amount and we have no HSN yet
                if not hsn and not nums and HSN_TOKEN_RE.match(tok.replace(",", "")) and len(tok) in (4, 6, 8):
                    hsn = tok
                else:
                    nums.append(val)

    # Expect at least qty, rate, amount (3 numbers) or qty, rate (2 numbers)
    if len(nums) < 2:
        return None

    qty = nums[0]
    rate = nums[1]
    if qty <= 0 or rate <= 0:
        return None

    disc = Decimal("0")
    gst = Decimal("0")
    if len(pcts) == 1:
        gst = pcts[0]
    elif len(pcts) == 2:
        # Either CGST + SGST (equal halves) or Disc% + GST%
        if pcts[0] == pcts[1] and pcts[0] <= Decimal("20"):
            gst = pcts[0] + pcts[1]
        else:
            disc, gst = pcts[0], pcts[1]
    elif len(pcts) >= 3:
        disc = pcts[0]
        gst = pcts[1] + pcts[2]

    if gst > Decimal("100") or disc >= Decimal("100"):
        return None

    # Missing quantity leaves RATE GST% GST_AMOUNT LINE_TOTAL after expiry.
    missing_qty = (expiry and len(nums) == 3 and len(pcts) == 1
                   and len(right) >= 5 and right[-5] == expiry and right[-3].endswith("%"))
    if missing_qty:
        rate, tax_amount, line_total = nums
        base = line_total - tax_amount
        qty = None
        if (base > 0 and gst > 0 and base < 10**15 and rate >= Decimal("0.0001")
                and base % rate == 0 and
                (base * gst / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) == tax_amount):
            qty = base / rate
    item = {
        "name": name[:120],
        "qty": _fmt_decimal(qty) if qty is not None else "",
        "rate": _fmt_decimal(rate),
        "gst": _fmt_decimal(gst),
    }
    if missing_qty:
        item["_review_qty"] = True
    if hsn:
        item["hsn"] = hsn
    if unit:
        item["unit"] = unit
    if batch:
        item["batch"] = batch
    if expiry:
        item["expiry"] = expiry
    if disc > 0:
        item["disc"] = _fmt_decimal(disc)
    return item


def _parse_tax_amount_table(text):
    """Parse invoice tables with separate TAX-amount and line-total columns."""
    lines = text.splitlines()
    header_index = next((
        idx for idx, line in enumerate(lines)
        if re.search(r"\b(?:QTY|QUANTITY)\b", line, re.I)
        and re.search(r"\bRATE\b", line, re.I)
        and re.search(r"\bTAX\b", line, re.I)
        and re.search(r"\bAMOUNT\b", line, re.I)
        and not re.search(r"\bGST\s*RATE\b", line, re.I)
    ), None)
    if header_index is None:
        return []

    parsed = []
    for line in lines[header_index + 1:]:
        columns = re.split(r"\s{2,}", line.strip())
        if len(columns) < 7 or not re.fullmatch(r"\d{1,4}\.?", columns[0]):
            continue
        name = columns[1].strip(" .-|:")
        hsn = columns[2].strip(" .-|:")
        qty_token = re.sub(r"[,.]$", "", columns[3].strip())
        rate = _to_decimal(columns[4].replace("₹", "").strip())
        tax_amount = _to_decimal(columns[5].replace("₹", "").strip())
        amount = _to_decimal(columns[6].replace("₹", "").strip())
        quantity_match = re.fullmatch(r"([\d,]+(?:\.\d{1,4})?)\s*([A-Za-z]{1,8})?", qty_token)
        if (not name or not re.search(r"[A-Za-z]{2,}", name) or not HSN_TOKEN_RE.fullmatch(hsn)
                or not quantity_match or rate is None or amount is None):
            continue
        qty = _to_decimal(quantity_match.group(1))
        if qty is None or qty <= 0 or rate <= 0:
            continue

        name = re.sub(r"(?i)(\d+\s*mm)(solvent)(ink)(cartridge)", r"\1 \2 \3 \4", name)
        item = {
            "name": re.sub(r"\s+", " ", name)[:120],
            "qty": _fmt_decimal(qty),
            "rate": _fmt_decimal(rate),
            "gst": "0",
            "hsn": hsn,
        }
        if quantity_match.group(2):
            item["unit"] = quantity_match.group(2).upper()
        base = (qty * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if tax_amount is not None and tax_amount >= 0 and base > 0:
            rate_pct = (tax_amount * 100 / base).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            expected_amount = (base + tax_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if Decimal("0") <= rate_pct <= Decimal("100") and expected_amount == amount:
                item["gst"] = _fmt_decimal(rate_pct)
        parsed.append(item)
    return parsed


def _parse_cmhp_sales_table(text):
    """Parse CMHP's itemized sales invoice where taxable, GST and total are columns."""
    if not (re.search(r"\bPRODUCT\s+DESCRIPTION\b", text, re.I)
            and re.search(r"\bTAXABLE\s+VALUE\b", text, re.I)
            and re.search(r"\bIGST\b", text, re.I)):
        return []

    parsed = []
    for line in text.splitlines():
        match = re.match(r"^\s*(\d{1,3})\.?\s+(.+?)\s*$", line)
        if not match:
            continue
        serial, body = match.groups()
        tokens = body.split()
        hsn_index = next((i for i, token in enumerate(tokens)
                          if HSN_TOKEN_RE.fullmatch(token.strip(".,")) and len(token.strip(".,")) in (6, 8)), None)
        if hsn_index is None or hsn_index < 1:
            continue
        # Columns after HSN: batch, qty, rate, printed amount, taxable,
        # GST rate, GST amount, line total. Validate the arithmetic before use.
        if len(tokens) < hsn_index + 9:
            continue
        name_tokens = tokens[:hsn_index]
        if len(name_tokens) > 1 and name_tokens[0].strip(".") == serial:
            name_tokens = name_tokens[1:]
        pack = ""
        if name_tokens and re.fullmatch(r"(?:\d+(?:\.\d+)?\s*(?:GM|GMS|KG|MG|ML|L)|KIT)", name_tokens[-1], re.I):
            pack = name_tokens.pop().upper().replace(" ", "")
        hsn = tokens[hsn_index].strip(".,")
        batch = tokens[hsn_index + 1].strip(".,")
        values = [_to_decimal(token.replace(",", "")) for token in tokens[hsn_index + 2:hsn_index + 9]]
        if len(values) != 7 or any(value is None for value in values):
            continue
        qty, rate, printed_base, taxable, gst, tax_amount, line_total = values
        calculated_base = (qty * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        calculated_tax = (taxable * gst / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if (qty <= 0 or rate <= 0 or gst < 0 or gst > 100
                or calculated_base != printed_base or printed_base != taxable
                or calculated_tax != tax_amount
                or (taxable + tax_amount).quantize(Decimal("0.01")) != line_total):
            continue
        name = " ".join(name_tokens).strip(" .-|:")
        if not re.search(r"[A-Za-z]{2,}", name):
            continue
        item = {"name": re.sub(r"\s+", " ", name)[:120], "qty": _fmt_decimal(qty),
                "rate": _fmt_decimal(rate), "gst": _fmt_decimal(gst), "hsn": hsn,
                "batch": batch}
        if pack:
            item["pack"] = pack
        parsed.append(item)
    return parsed


def _parse_nenshi_purchase_table(text):
    """Parse Nenshi's GST invoice table with paired SGST/CGST row amounts."""
    if not (re.search(r"\bTRANSACTION\b", text, re.I)
            and re.search(r"\bTAXABLE\b", text, re.I)
            and re.search(r"\bGST\b", text, re.I)
            and re.search(r"\bHSN\b", text, re.I)):
        return []

    lines = text.splitlines()
    parsed = []
    for index, line in enumerate(lines):
        match = re.match(r"^\s*(\d{1,3})\.?\s+(.+?)\s*$", line)
        if not match:
            continue
        serial, body = match.groups()
        tokens = body.split()
        hsn_index = next((i for i, token in enumerate(tokens)
                          if HSN_TOKEN_RE.fullmatch(token.strip(".,")) and len(token.strip(".,")) == 8), None)
        if hsn_index is None or hsn_index < 1 or len(tokens) <= hsn_index + 7:
            continue
        # Nenshi prints Batch, Mfg, Exp, MRP, Qty, optional Free, Rate,
        # Transaction value, Discount, Taxable amount, then GST components.
        sgst_index = next((i for i in range(hsn_index + 1, len(tokens))
                           if tokens[i].upper() == "SGST"), None)
        if sgst_index is None or sgst_index < hsn_index + 7:
            continue
        batch = tokens[hsn_index + 1].strip(".,")
        mfg = tokens[hsn_index + 2].strip(".,") if re.fullmatch(r"\d{1,2}/\d{2,4}", tokens[hsn_index + 2]) else ""
        expiry_index = hsn_index + 3 if mfg else hsn_index + 2
        expiry = tokens[expiry_index].strip(".,") if re.fullmatch(r"\d{1,2}/\d{2,4}", tokens[expiry_index]) else ""
        numeric_start = expiry_index + 1
        numbers = [_to_decimal(token.replace(",", "")) for token in tokens[numeric_start:sgst_index]
                   if _to_decimal(token.replace(",", "")) is not None]
        if len(numbers) not in (6, 7):
            continue
        qty = numbers[-5] if len(numbers) == 6 else numbers[-6]
        rate, transaction, discount, taxable = numbers[-4:]
        component_values = [_to_decimal(tokens[i].replace(",", ""))
                            for i in range(sgst_index + 1, min(sgst_index + 4, len(tokens)))
                            if _to_decimal(tokens[i].replace(",", "")) is not None]
        if len(component_values) < 2:
            continue
        component_rate, sgst_amount = component_values[-2:]
        following = " ".join(lines[index + 1:index + 3])
        cgst = re.search(r"\bCGST\s+(\d+(?:\.\d{1,2})?)\s+([\d,]+(?:\.\d{1,2})?)", following, re.I)
        if not cgst:
            continue
        cgst_rate, cgst_amount = map(_to_decimal, cgst.groups())
        expected_component = (taxable * component_rate / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if (qty <= 0 or rate <= 0 or discount != 0 or taxable != (qty * rate).quantize(Decimal("0.01"))
                or transaction != taxable or cgst_rate != component_rate
                or sgst_amount != expected_component or _to_decimal(cgst_amount) != expected_component):
            continue
        name_tokens = tokens[:hsn_index]
        if name_tokens and name_tokens[0].strip(".") == serial:
            name_tokens = name_tokens[1:]
        name = " ".join(name_tokens).strip(" .-|:")
        if not re.search(r"[A-Za-z]{2,}", name):
            continue
        parsed.append({"name": re.sub(r"\s+", " ", name)[:120], "qty": _fmt_decimal(qty),
                       "rate": _fmt_decimal(rate), "gst": _fmt_decimal(component_rate * 2),
                       "hsn": tokens[hsn_index].strip(".,"), "batch": batch,
                       **({"expiry": expiry} if expiry else {}),
                       **({"mfg": mfg} if mfg else {})})
    return parsed


def _append_reconciled_packing(items, text, printed_total, round_off):
    """Keep separately printed packing charges when their tax reconciles exactly."""
    packing_match = re.search(r"\bPostage\s*&\s*Packing\s+([\d,]+(?:\.\d{1,2})?)", text, re.I)
    tax_match = re.search(r"\bAdd\s*:\s*IGST\s+([\d,]+(?:\.\d{1,2})?)", text, re.I)
    if not items or not packing_match or not tax_match or printed_total is None:
        return False
    packing = _to_decimal(packing_match.group(1))
    summary_tax = _to_decimal(tax_match.group(1))
    if packing is None or summary_tax is None or packing <= 0:
        return False
    line_base = Decimal("0")
    line_tax = Decimal("0")
    for item in items:
        qty, rate = _to_decimal(item.get("qty")), _to_decimal(item.get("rate"))
        gst = _to_decimal(item.get("gst"))
        if qty is None or rate is None or gst is None:
            return False
        base = (qty * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        line_base += base
        line_tax += (base * gst / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    packing_tax = summary_tax - line_tax
    if packing_tax < 0:
        return False
    packing_rate = (packing_tax * 100 / packing).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if (packing_tax - (packing * packing_rate / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            or line_base + line_tax + packing + packing_tax + round_off != printed_total):
        return False
    items.append({"name": "Postage & Packing", "qty": "1", "rate": _fmt_decimal(packing),
                  "gst": _fmt_decimal(packing_rate), "unit": "NOS", "charge": True})
    return True


def _header_supplier(text):
    """Use the issuer name in the invoice masthead when no explicit seller label exists."""
    excluded = {
        "TAX INVOICE", "INVOICE", "ORIGINAL", "ORIGINAL FOR RECIPIENT", "TAX INVOICE ORIGINAL FOR RECIPIENT",
        "GST INVOICE", "CASH MEMO", "BILL OF SUPPLY",
    }
    for line in text.splitlines()[:12]:
        candidate = re.sub(r"\s+", " ", line).strip(" :,-.;|*")
        normalized = re.sub(r"\s+", " ", candidate).upper()
        compact = re.sub(r"[^A-Z]", "", normalized)
        is_invoice_heading = compact.startswith(("TAXINVOICE", "INVOICE", "ORIGINAL", "BILLOFSUPPLY", "CASHMEMO"))
        if (not candidate or normalized in excluded or is_invoice_heading or re.search(r"\d", candidate)
                or re.search(r"\b(?:GSTIN|PAN|PHONE|MOBILE|ADDRESS|NAME|INVOICE\s*(?:NO|DATE)|DUE\s*DATE|CONSIGNEE|BUYER|SHIP\s*TO|BILL\s*TO|PLACE\s*OF\s*SUPPLY|FREIGHT|REVERSE\s+CHARGE|PRODUCT\s+DESCRIPTION|HSN|QTY|QUANTITY|TAXABLE|IGST|CGST|SGST|TOTAL|WEBSITE|E-?MAIL|WWW)\b", candidate, re.I)
                or len(re.findall(r"[A-Za-z]", candidate)) < 5):
            continue
        return candidate[:120]
    return ""


def _header_customer(text):
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        if not re.search(r"\b(?:BILL\s*TO|BILLED\s*TO|BILLEDTO|DETAILS\s+OF\s+RECEIVER|SHIP\s*TO|CONSIGNEE|NAME\s*&\s*ADDRESS\s*OF\s*BUYER)\b", line, re.I):
            continue
        for candidate_line in lines[idx + 1:idx + 4]:
            candidate_line = candidate_line.strip()
            if not candidate_line:
                continue
            if re.search(r"\bNAME\s*&\s*ADDRESS\s*OF\s*(?:BUYER|CONSIGNEE)\b", candidate_line, re.I):
                continue
            name_match = re.search(
                r"\bNAME\s*[:\-]\s*(.+?)(?=\s+(?:INVOICE|DATE|REVERSE\s+CHARGE|GSTIN|STATE|BUYER|ADDRESS|CONSIGNEE)\b|\s+NAME\s*[:&]|$)",
                candidate_line, re.I,
            )
            if name_match:
                return re.sub(r"\s+", " ", name_match.group(1)).strip(" :,-.;|")[:120]
            columns = re.split(r"\s{2,}", candidate_line)
            first = columns[0].strip(" :,-.;|") if columns else ""
            first = re.sub(r"^(?:name\s*[:\-]?\s*)", "", first, flags=re.I)
            if (len(re.findall(r"[A-Za-z]", first)) >= 3
                    and not re.match(r"^(?:ADDRESS|PHONE|GSTIN|STATE|PAN)\b", first, re.I)):
                return first[:120]
    return ""


def _invoice_number(text):
    reserved = {"INVOICE", "BILL", "DATE", "DUE", "NUMBER", "NO", "ORIGINAL"}
    pattern = re.compile(
        r"\b(?:tax\s*)?(?:invoice|bill|inv)\s*(?:number|no\.?(?![A-Za-z])|#|ref\.?(?![A-Za-z]))\s*[:#\-：]?\s*([A-Z0-9][\w./-]*)",
        re.I,
    )
    for match in pattern.finditer(text):
        value = match.group(1).strip("./-")
        compact_value = re.sub(r"[^A-Z]", "", value.upper())
        if value and value.upper() not in reserved and not compact_value.startswith(("INVOICE", "DATE", "DUEDATE", "NUMBER")):
            return value

    lines = text.splitlines()
    for index, line in enumerate(lines):
        if re.search(r"\b(?:invoice|bill|inv)\s*(?:number|no\.?(?![A-Za-z])|#|ref\.?(?![A-Za-z]))", line, re.I):
            for value_line in lines[index + 1:index + 5]:
                values = re.split(r"\s{2,}", value_line.strip())
                for value in values:
                    candidate = value.strip(" :#./-")
                    compact = re.sub(r"[^A-Z]", "", candidate.upper())
                    if (candidate.upper() not in reserved
                            and not compact.startswith(("INVOICE", "DATE", "DUEDATE", "NUMBER"))
                            and not _parse_date(candidate)
                            and re.search(r"\d", candidate)
                            and re.fullmatch(r"[A-Z0-9][\w./-]{0,119}", candidate, re.I)):
                        return candidate
    for match in re.finditer(r"\b(?:invoice|bill|inv)\s*(?:number|no\.?(?![A-Za-z])|#|ref\.?)", text, re.I):
        preceding = text[:match.start()].splitlines()[-12:]
        for line in reversed(preceding):
            candidate = line.strip().strip(":#./- ")
            compact = re.sub(r"[^A-Z]", "", candidate.upper())
            if (not candidate or compact in {"TAXINVOICE", "INVOICE", "ORIGINAL", "DATE", "DUEDATE"}
                    or _parse_date(candidate) or GSTIN_RE.fullmatch(candidate.upper())
                    or not re.search(r"\d", candidate)
                    or re.search(r"\b(?:GSTIN|PAN|MOBILE|PHONE|ADDRESS|INVOICE|DATE)\b", candidate, re.I)):
                continue
            if re.fullmatch(r"[A-Z0-9][\w./-]{0,119}", candidate, re.I):
                return candidate
    return ""


def _invoice_total(text):
    lines = text.splitlines()
    priority = re.compile(
        r"\b(?:grand\s*total|net\s*(?:bill\s*)?(?:payable|amount)|bill\s*amount|invoice\s*total|amount\s*payable|total\s*amount)\b",
        re.I,
    )
    for line in reversed(lines):
        if not priority.search(line):
            continue
        amounts = re.findall(r"(?<![A-Za-z0-9.])\d[\d,]*(?:\.\d{1,2})?", line)
        if amounts:
            return amounts[-1].replace(",", "")

    for index, line in enumerate(lines):
        if not priority.search(line):
            continue
        for previous in reversed(lines[max(0, index - 12):index]):
            candidate = previous.strip().replace("₹", "").replace("Rs.", "").strip()
            amount_match = re.fullmatch(r"[\d,]+(?:\.\d{1,2})?", candidate)
            if amount_match:
                return amount_match.group(0).replace(",", "")

    for line in reversed(lines):
        if not re.match(r"^\s*total\b", line, re.I) or re.search(r"\b(?:tax|gst|qty|quantity|taxable)\b", line, re.I):
            continue
        amounts = re.findall(r"(?<![A-Za-z0-9.])\d[\d,]*(?:\.\d{1,2})?", line)
        if amounts:
            return amounts[-1].replace(",", "")
    return ""


def _useful_pdf_text(text):
    compact = re.sub(r"\W", "", text or "")
    return len(compact) >= 60 and bool(
        re.search(r"\b(?:invoice|bill|gstin)\b", text, re.I) or GSTIN_RE.search(text.upper())
    )


def _tax_summary(text):
    """Read printed taxable and GST summary rows without treating them as item rows."""
    taxable = None
    for line in text.splitlines():
        match = re.match(
            r"^\s*(?:taxable\s*(?:value|amount)?|sub\s*total)\s*[:\-]?\s*(?:₹|Rs\.?|INR\s*)?\s*([\d,]+(?:\.\d{1,2})?)\s*$",
            line, re.I,
        )
        if match:
            taxable = _to_decimal(match.group(1))
            break

    components = []
    for line in text.splitlines():
        match = re.match(r"^\s*(CGST|SGST|IGST|UTGST)(?![A-Za-z])(.*)$", line, re.I)
        if not match:
            continue
        kind, tail = match.group(1).upper(), match.group(2)
        rate_match = re.search(r"(?<![\d.])(\d+(?:\.\d{1,2})?)\s*%", tail)
        rate = _to_decimal(rate_match.group(1)) if rate_match else None
        amount_text = tail
        if rate_match:
            amount_text = amount_text[:rate_match.start()] + " " + amount_text[rate_match.end():]
        amounts = re.findall(r"(?<![A-Za-z0-9.])(?:₹\s*|Rs\.?\s*|INR\s*)?([\d][\d,]*(?:\.\d{1,2})?)", amount_text, re.I)
        amount = _to_decimal(amounts[-1]) if amounts else None
        components.append({"kind": kind, "rate": rate, "amount": amount})
    return taxable, components


def _apply_uniform_summary_gst(items, components, summary_taxable, printed_total, round_off):
    """Infer a common item GST rate only when the invoice summary reconciles exactly."""
    if not items or not components or summary_taxable is None:
        return None
    if any(_to_decimal(item.get("gst", "0")) != Decimal("0") for item in items):
        return None

    kinds = [row["kind"] for row in components]
    if len(set(kinds)) != len(kinds):
        return None
    kind_set = set(kinds)
    if kind_set == {"IGST"} and len(components) == 1:
        pass
    elif kind_set in ({"CGST", "SGST"}, {"CGST", "UTGST"}) and len(components) == 2:
        pass
    else:
        return None

    bases = []
    try:
        for item in items:
            qty, rate = _to_decimal(item.get("qty")), _to_decimal(item.get("rate"))
            disc = _to_decimal(item.get("disc", "0")) or Decimal("0")
            if qty is None or rate is None or qty <= 0 or rate <= 0 or disc < 0 or disc >= 100:
                return None
            bases.append(((qty * rate) * (Decimal("100") - disc) / 100).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP))
    except (InvalidOperation, TypeError):
        return None
    item_base = sum(bases, Decimal("0"))
    if item_base <= 0 or item_base != summary_taxable:
        return None

    rates = []
    for row in components:
        rate = row["rate"]
        if rate is None and row["amount"] is not None:
            rate = (row["amount"] * 100 / item_base).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if rate is None or rate <= 0 or rate > 100 or row["amount"] is None:
            return None
        expected = sum(
            ((base * rate / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) for base in bases),
            Decimal("0"),
        )
        if expected != row["amount"]:
            return None
        rates.append(rate)

    if kind_set != {"IGST"} and rates[0] != rates[1]:
        return None
    total_rate = sum(rates, Decimal("0"))
    tax_total = sum((row["amount"] for row in components), Decimal("0"))
    if printed_total is not None and (item_base + tax_total + round_off != printed_total):
        return None
    for item in items:
        item["gst"] = _fmt_decimal(total_rate)
    return total_rate


def scan(upload, own_company_names=None):
    if not upload or not 0 < upload.size <= MAX_UPLOAD_BYTES:
        raise ValueError("Choose a JPG, PNG or PDF up to 12 MB")
    previews = []
    page_texts = []
    all_scores = []
    native_text_pages = 0
    with lock:
        try:
            from PIL import Image, ImageOps
            upload.seek(0)
            is_pdf = upload.read(5) == b"%PDF-"
            upload.seek(0)
            if is_pdf:
                import pypdfium2 as pdf
                with pdf.PdfDocument(upload.read()) as doc:
                    total_pages = len(doc)
                    if total_pages < 1 or total_pages > MAX_PDF_PAGES:
                        raise ValueError(f"PDF must have 1 to {MAX_PDF_PAGES} pages (found {total_pages})")
                    for idx in range(total_pages):
                        page = doc[idx]
                        w, h = page.get_size()
                        scale = 2100 / max(w, h, 1)
                        image = page.render(scale=scale).to_pil().copy()
                        previews.append(_encode_preview_jpeg(image))
                        native_text = page.get_textpage().get_text_range()
                        if _useful_pdf_text(native_text):
                            txt, scores = native_text, []
                            native_text_pages += 1
                        elif _blank_page(image):
                            txt, scores = "", []
                            native_text_pages += 1
                        else:
                            txt, scores = _reconstruct_page_rows(image)
                        page_texts.append((f"--- Page {idx + 1} ---\n{txt}" if total_pages > 1 else txt))
                        all_scores.extend(scores)
            else:
                image = Image.open(upload, formats=["JPEG", "PNG"])
                if image.width * image.height > MAX_IMAGE_PIXELS:
                    raise ValueError("Image exceeds 20 megapixels")
                image = ImageOps.exif_transpose(image)
                previews.append(_encode_preview_jpeg(image))
                txt, scores = _reconstruct_page_rows(image)
                page_texts.append(txt)
                all_scores.extend(scores)
        except ValueError:
            raise
        except ImportError as exc:
            missing = getattr(exc, "name", None) or "OCR package"
            raise ValueError(f"Install invoice OCR dependencies on this server (missing: {missing})") from exc
        except Exception as exc:
            raise ValueError("Cannot read document. Use a clear JPG, PNG or PDF (up to 10 pages).") from exc

    avg_score = (round(sum(all_scores) / len(all_scores), 3) if all_scores
                 else 1.0 if native_text_pages == len(page_texts) else 0.0)
    if len(page_texts) > 1:
        per_page = [parse(txt, avg_score=avg_score, own_company_names=own_company_names) for txt in page_texts]
        numbered = [p for p in per_page if p.get("number")]
        if len({p["number"] for p in numbered}) >= 2:
            first = per_page[0]
            first["page_count"] = len(page_texts)
            first["previews"] = [previews[0]] if previews else []
            first["warnings"].insert(
                0,
                f"Detected {len(per_page)} separate invoices in this PDF. Showing page 1; remaining bills are queued.",
            )
            extras = []
            for idx, page_bill in enumerate(per_page[1:], start=1):
                page_bill["page_count"] = 1
                if idx < len(previews):
                    page_bill["previews"] = [previews[idx]]
                extras.append(page_bill)
            first["extra_bills"] = extras
            return first
    result = parse("\n".join(page_texts), avg_score=avg_score, own_company_names=own_company_names)
    result["page_count"] = len(page_texts)
    if previews:
        result["previews"] = previews
    return result


def _matches_company(candidate, company_names):
    candidate_tokens = set(re.findall(r"[A-Z0-9]+", (candidate or "").upper()))
    if not candidate_tokens:
        return False
    ignored = {"PVT", "PRIVATE", "LTD", "LIMITED", "LLP", "INC", "CORP", "CORPORATION",
               "PHARMA", "PHARMACEUTICAL", "PHARMACEUTICALS", "COMPANY", "CO"}
    candidate_tokens -= ignored
    for name in company_names or ():
        tokens = set(re.findall(r"[A-Z0-9]+", (name or "").upper())) - ignored
        if tokens and (candidate_tokens == tokens or candidate_tokens & tokens):
            return True
    return False


def parse(text, avg_score=None, own_company_names=None):
    def find(pattern, use_last=False):
        matches = list(re.finditer(pattern, text, re.I | re.M))
        if not matches:
            return ""
        chosen = matches[-1] if use_last else matches[0]
        return chosen.group(1).strip()

    raw_supplier = find(r"^(?:supplier|vendor|seller|sold\s*by|billed\s*by|from)\s*[:\-]\s*(.+)$")
    raw_customer = find(r"^(?:customer|buyer|bill\s*to|billed\s*to|ship\s*to|consignee|sold\s*to)\s*[:\-]\s*(.+)$")
    raw_generic = find(r"^(?:party|account)\s*[:\-]\s*(.+)$")

    # Some digitally generated sales bills put the issuer name only in the
    # signature footer (and render the masthead as a logo). Use that explicit
    # issuer cue to distinguish them from supplier invoices addressed to CMHP.
    if not raw_supplier:
        for own_name in sorted((name for name in (own_company_names or ()) if name), key=len, reverse=True):
            if own_name and re.search(r"\bfor\s+" + re.escape(own_name) + r"\b", text, re.I):
                raw_supplier = own_name
                break
    if not raw_supplier:
        footer_supplier = re.search(
            r"(?im)^\s*For\s+([A-Z][A-Z0-9&.,' -]{2,100}?)(?=\s{2,}|\s+(?:TSC|TOTAL|NET\s+AMOUNT|AUTHORISED|AUTHORIZED)|$)",
            text,
        )
        if footer_supplier:
            raw_supplier = footer_supplier.group(1).strip()
    if not raw_supplier:
        raw_supplier = _header_supplier(text)
    if not raw_customer:
        raw_customer = _header_customer(text)

    supplier, sup_stripped = _clean_party_name(raw_supplier)
    customer, cust_stripped = _clean_party_name(raw_customer)
    generic_party, gen_stripped = _clean_party_name(raw_generic)

    supplier_is_ours = _matches_company(supplier, own_company_names)
    customer_is_ours = _matches_company(customer, own_company_names)
    if supplier_is_ours and not customer_is_ours:
        suggested_kind = "Sales"
        party = customer or generic_party
    elif customer_is_ours and not supplier_is_ours:
        suggested_kind = "Purchase"
        party = supplier or generic_party
    elif supplier and not customer:
        suggested_kind = "Purchase"
        party = supplier
    elif customer and not supplier:
        suggested_kind = "Sales"
        party = customer
    else:
        suggested_kind = "Purchase"
        party = supplier or customer or generic_party

    gstins = []
    for m in GSTIN_RE.finditer(text.upper()):
        val = m.group(1)
        if val not in gstins:
            gstins.append(val)
    # In a supplier invoice the first GSTIN belongs to the seller; in a sales
    # invoice the bill-to/customer GSTIN is usually the last one on the page.
    gstin = (gstins[-1] if suggested_kind == "Sales" else gstins[0]).upper() if gstins else ""

    raw_number = _invoice_number(text)
    date_text = re.sub(r"(\b\d{1,2}[./-])\s*\n\s*(\d{2,4}\b)", r"\1\2", text)
    raw_date = ""
    dm = re.search(r"\b(?:invoice\s*|bill\s*|inv\.?\s*)?date\s*[:\-]\s*([^\n]+)", date_text, re.I | re.M)
    if dm:
        raw_date = dm.group(1).strip()
    parsed_date = _parse_date(raw_date)
    if not parsed_date:
        fb = re.search(r"\b(\d{2}[/-]\d{2}[/-]\d{4}|\d{4}-\d{2}-\d{2})\b", date_text)
        parsed_date = _parse_date(fb.group(1) if fb else "")

    raw_total = _invoice_total(text)
    round_match = re.search(r"\bRounding\s*Off\s*\(\s*([+-]?)\s*\)\s*([\d,]+(?:\.\d{1,2})?)", text, re.I)
    if round_match:
        sign, amount = round_match.groups()
        raw_round_off = ("-" if sign == "-" else "" if not sign or sign == "+" else sign) + amount.replace(",", "")
    else:
        raw_round_off = find(r"^(?:round\s*off|rounding)(?:\s*[:\-]\s*|\s*(?:Rs\.?|INR|₹)\s*|\s)+([+-]?\s*[\d.]+)", use_last=True).replace(" ", "")

    items = _parse_cmhp_sales_table(text)
    if not items:
        items = _parse_nenshi_purchase_table(text)
    if not items:
        items = _parse_tax_amount_table(text)
    qty_reviews = []
    if not items:
        for line in text.splitlines():
            parsed_item = _parse_item_line(line)
            if parsed_item:
                items.append(parsed_item)
                if parsed_item.pop("_review_qty", False):
                    qty_reviews.append(len(items))

    summary_taxable, tax_components = _tax_summary(text)
    printed_total = _to_decimal(raw_total) if raw_total else None
    rounding = (_to_decimal(raw_round_off) or Decimal("0")) if raw_round_off else Decimal("0")
    inferred_rounding = False
    if not raw_round_off and printed_total is not None and items:
        calculated = Decimal("0")
        for item in items:
            qty, rate, gst = (_to_decimal(item.get(key)) for key in ("qty", "rate", "gst"))
            if qty is None or rate is None or gst is None:
                calculated = Decimal("0")
                break
            base = (qty * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            calculated += base + (base * gst / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        delta = printed_total - calculated
        if calculated > 0 and Decimal("0") < abs(delta) <= Decimal("0.50"):
            rounding = delta
            raw_round_off = _fmt_decimal(delta)
            inferred_rounding = True
    if items:
        _append_reconciled_packing(items, text, printed_total, rounding)
    inferred_gst = _apply_uniform_summary_gst(items, tax_components, summary_taxable, printed_total, rounding)

    warnings = [f"Row {i} · OCR missed quantity. Check the calculated quantity or enter it from the bill."
                for i in qty_reviews]
    if supplier and customer and not (supplier_is_ours or customer_is_ours):
        warnings.append("Confirm Purchase or Sales: OCR could not match either printed party to this ERP company.")
    if inferred_gst is not None:
        warnings.append(f"GST rate {_fmt_decimal(inferred_gst)}% was filled from the invoice tax summary. Verify it on every line.")
    elif tax_components and items and all(_to_decimal(item.get("gst", "0")) == Decimal("0") for item in items):
        warnings.append("GST appears in the invoice summary, but could not be matched safely to each item. Enter each item's GST rate manually.")
    if sup_stripped or cust_stripped or gen_stripped:
        warnings.append("Contact/phone details were stripped from party name. Please verify.")
    if (re.search(r"\btax\s+is\s+payable\s+on\s+reverse\s+charge\b", text, re.I)
            or re.search(r"\breverse\s+charge\s*[:\-]?\s*(?:Y|YES|APPLICABLE)\b", text, re.I)
            or "TAXISPAYBLEONREVERSECHARGE" in re.sub(r"[^A-Z]", "", text.upper())):
        warnings.append("Reverse charge is stated on the invoice. Verify the RCM tax and ledger treatment with the accountant before posting.")
    if inferred_rounding:
        warnings.append(f"Round-off ₹{_fmt_decimal(rounding)} was inferred from the printed total. Verify against the invoice.")
    if avg_score is not None and avg_score < 0.70:
        warnings.append("Low OCR clarity (blurry or handwritten text possible). Verify every field carefully.")
    if not items:
        warnings.append("No item rows matched automatically. Add or review line items manually.")
    if not parsed_date:
        warnings.append("Invoice date could not be read reliably. Enter the genuine invoice date.")
    if not raw_total:
        warnings.append("Grand total could not be read reliably. Verify calculated total.")

    conf_level = _confidence_level(avg_score)
    confidence = {
        "overall": conf_level,
        "score": avg_score,
        "fields": {
            "number": conf_level if raw_number else "low",
            "date": conf_level if parsed_date else "low",
            "party": conf_level if party else "low",
            "gstin": "high" if GSTIN_RE.fullmatch(gstin) else ("medium" if gstin else "low"),
            "total": conf_level if raw_total else "low",
            "items": conf_level if items else "low",
        },
    }

    data = {
        "kind": suggested_kind,
        "number": raw_number[:120],
        "party": party,
        "supplier": supplier,
        "customer": customer,
        "gstin": gstin,
        "gstins": gstins,
        "tax": "IGST" if any(row["kind"] == "IGST" for row in tax_components) or re.search(r"\bIGST\b", text, re.I) else
               "Local" if any(row["kind"] in ("CGST", "SGST", "UTGST") for row in tax_components) or re.search(r"\b(?:CGST|SGST|UTGST)\b", text, re.I) else "",
        "total": raw_total,
        "round_off": raw_round_off,
        "date": parsed_date,
        "items": items,
        "text": text[:32000],
        "confidence": confidence,
        "warnings": warnings,
    }
    return data
