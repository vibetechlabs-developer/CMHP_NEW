"""Editable OCR drafts. No ERP material, release or dispatch mutations."""
import hashlib
import re
from datetime import date
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.core.paginator import Paginator
from django.core import signing
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.audit.models import AuditLog
from apps.audit.services import record
from . import invoice_ocr, tally_sales as tally
from .models import ScannedBill, DocumentRevision
from .tally_views import TallySalesView, fiscal_year, TARGET, SAMPLE_TARGET
from .tally_policy import issued as issued_sale
from . import tally_sync as sync

SALT = "cmhp.scan.review.v1"
SCAN_SALE = "tally.scan.sales"
SCAN_BUY = "tally.scan.purchase"


def clean(value, label, limit=120, optional=False):
    if not isinstance(value, str) or not value.isprintable() or len(value) > limit or (not optional and not value.strip()):
        raise ValueError(f"Check {label}.")
    return value.strip()


def number(value, label, signed=False):
    if not isinstance(value, str) or not re.fullmatch(r"-?\d{1,10}(\.\d{1,4})?", value):
        raise ValueError(f"Check {label}. Enter a decimal value.")
    n = Decimal(value)
    if not signed and n < 0:
        raise ValueError(f"Check {label}.")
    return n


def validate(raw):
    if not isinstance(raw, dict):
        raise ValueError("Invoice required.")
    data = {k: clean(raw.get(k), k) for k in ("kind", "number", "party", "date", "tax")}
    if data["kind"] not in ("Purchase", "Sales") or data["tax"] not in ("Local", "IGST", "None"):
        raise ValueError("Choose voucher type and tax split.")
    day = date.fromisoformat(data["date"])
    if day.isoformat() != data["date"] or not 1900 <= day.year <= 9998:
        raise ValueError("Check invoice date.")
    data["gstin"] = clean(raw.get("gstin", ""), "GSTIN", 15, True).upper()
    if data["gstin"] and not re.fullmatch("[0-9A-Z]{15}", data["gstin"]):
        raise ValueError("Check party GSTIN.")
    items = raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 100:
        raise ValueError("Enter 1–100 items.")
    data["items"] = []
    base = tax = Decimal(0)
    for i, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise ValueError("Check item fields.")
        row = {"name": clean(item.get("name"), f"item {i} name")}
        row["unit"] = clean(item.get("unit") or "NOS", "unit", 32).upper()
        for key in ("batch", "expiry", "hsn", "pack", "mfg"):
            if item.get(key):
                row[key] = clean(item[key], key, 64)
        # Discount is optional in scanner drafts; older drafts may still carry it.
        qty = number(item.get("qty"), f"item {i} qty")
        rate = number(item.get("rate"), f"item {i} rate")
        disc = number(item.get("disc") or "0", f"item {i} disc")
        gst = number(item.get("gst"), f"item {i} gst")
        if qty <= 0 or rate <= 0 or disc >= 100 or gst > 100:
            raise ValueError(f"Check item {i} quantity, price and percentages.")
        if gst and data["tax"] == "None":
            raise ValueError("Choose Local or IGST for taxable lines.")
        gross = tally.money(qty * rate)
        taxable = gross - tally.money(gross * disc / 100)
        base += taxable
        tax += tally.money(taxable * gst / 100)
        row.update(qty=str(qty), rate=str(rate), disc=str(disc), gst=str(gst))
        data["items"].append(row)
    rounding = number(raw.get("round_off") or "0", "round off", True)
    total = number(raw.get("total"), "invoice total")
    expected = base + tax + rounding
    if abs(rounding) > 1 or rounding != tally.money(rounding):
        raise ValueError("Round off must be within ₹1 and use up to two decimals.")
    if base <= 0 or total <= 0 or total != expected:
        raise ValueError(f"Calculated total ₹{expected:.2f} does not match. Check lines, tax and round off.")
    # Split the rounded total once. Preserve an odd paisa instead of counting it twice.
    part = tally.money(tax / 2) if data["tax"] == "Local" else tax
    data.update(round_off=f"{rounding:.2f}", total=f"{total:.2f}", taxable=f"{base:.2f}",
                tax_part=f"{part:.2f}", tax_total=f"{tax:.2f}")
    key = "|".join([data["kind"], str(fiscal_year(data["date"])), data["number"].casefold()])
    if data["kind"] == "Purchase":
        key += "|" + data["party"].casefold()
    return data, hashlib.sha256(key.encode()).hexdigest()


def education_mode(config):
    return bool(settings.DEBUG and getattr(settings, "TALLY_LOCAL_SAMPLE", False)
                and config.get("company") == "CMHP PHARMA TEST")


def pilot_reasons(data, config):
    if not education_mode(config):
        return []
    reasons = []
    day = data["date"]
    if not "2026-04-01" <= day <= "2027-03-31" or day[-2:] not in ("01", "02"):
        reasons.append("Use a dummy bill dated the 1st or 2nd in FY 2026–27")
    buy = data["kind"] == "Purchase"
    roles = ["purchase" if buy else "sales"]
    if Decimal(data["tax_total"]):
        prefix = "input_" if buy else ""
        roles.extend(prefix + k for k in (["igst"] if data["tax"] == "IGST" else ["cgst", "sgst"]))
    if Decimal(data["round_off"]):
        roles.append("rounding")
    missing = [role.replace("_", " ").upper() for role in roles if not config.get(role)]
    if missing:
        reasons.append("Missing Tally Settings ledgers · " + ", ".join(missing))
    return reasons


def accounting(data, config, company, user):
    buy = data["kind"] == "Purchase"
    test = education_mode(config)
    if test:
        if not user.is_superuser:
            raise PermissionDenied("Test posting requires a mapped administrator.")
        reasons = pilot_reasons(data, config)
        if reasons:
            raise tally.Blocked("Draft only. " + ". ".join(reasons))
    if not test:
        if buy:
            if user.pk not in getattr(settings, "TALLY_PURCHASE_USERS", {}).get(company.code, []):
                raise tally.Blocked("Purchase scan posting requires explicit purchase access.")
            raise tally.Blocked("Purchase export disabled pending approved invoice authorization policy.")
        else:
            ids = list(DocumentRevision.objects.filter(company=company, kind="invoice",
                payload__dispatch_id__isnull=False, payload__data__invoice_no=data["number"]
            ).values_list("document_id", flat=True)[:2])
            if len(ids) != 1:
                raise tally.Blocked("Sales requires a matching issued dispatch invoice.")
            rev, issued = issued_sale(company, ids[0], config)
            party = issued["party"]
            if (party, issued["date"], issued["total"]) != (data["party"], data["date"], data["total"]):
                raise tally.Blocked("Scan differs from issued invoice.")
    sign = -1 if buy else 1
    tax = Decimal(data["tax_part"])
    prefix = "input_" if buy else ""
    amounts = {data["kind"].lower(): Decimal(data["taxable"]), "rounding": Decimal(data["round_off"])}
    if data["tax"] == "Local":
        amounts.update({prefix+"cgst": tax, prefix+"sgst": Decimal(data["tax_total"]) - tax})
    elif data["tax"] == "IGST":
        amounts[prefix+"igst"] = tax
    entries = [{"role": "party", "ledger": data["party"], "amount": str(-sign * Decimal(data["total"]))}]
    for role, amount in amounts.items():
        if not amount:
            continue
        if not config.get(role):
            raise tally.Blocked(f"Map {role.replace('_',' ')} in Tally Settings first.")
        entries.append({"role": role, "ledger": config[role], "amount": str(sign * amount)})
    if len({x["ledger"].casefold() for x in entries}) != len(entries):
        raise tally.Blocked("Ledger names must be distinct.")
    if not buy and not test:
        if {e["role"]: e["amount"] for e in issued["entries"]} != {e["role"]: e["amount"] for e in entries}:
            raise tally.Blocked("Tax or sales allocation differs from the dispatch invoice.")
        return issued
    lines = ", ".join(f"{x['name']} ({x['qty']} x {x['rate']})" for x in data["items"])
    return dict(company=config["company"], kind=data["kind"], party=data["party"], date=data["date"],
                total=data["total"], reference=data["number"], entries=entries, narration=lines[:500])


def serialize(obj):
    return {"id": obj.pk, "version": obj.version, "status": obj.status, "data": obj.data,
            "destination": obj.destination, "voucher": obj.voucher}


def owned(company, user):
    bills = ScannedBill.objects.filter(company=company)
    return bills if user.is_superuser else bills.filter(creator=user)


def save_draft(company, user, body):
    data, key = validate(body.get("bill"))
    with transaction.atomic():
        # Existing purchases were hashed without a supplier. Check their old key too.
        if data["kind"] == "Purchase":
            old = "|".join(["Purchase", str(fiscal_year(data["date"])), data["number"].casefold()])
            legacy = hashlib.sha256(old.encode()).hexdigest()
            existing = ScannedBill.objects.filter(company=company, fingerprint=legacy).exclude(pk=body.get("id")).first()
            if existing and existing.data["party"].casefold() == data["party"].casefold():
                raise tally.Blocked("Purchase already saved for this supplier.")
        if body.get("id") is not None:
            obj = get_object_or_404(owned(company, user).select_for_update(), pk=body["id"])
            if obj.version != body.get("version") or obj.status != "Draft":
                raise tally.Blocked("Draft changed or locked. Reload history.")
            obj.version += 1
        else:
            obj = ScannedBill(company=company, creator=user)
        obj.fingerprint, obj.data = key, data
        obj.save()
        record(actor=user, company=company, target_type="scanned.bill", target_id=obj.pk,
               action="scan.saved", after={"version": obj.version, "reference": data["number"]})
    return serialize(obj)


def transfer(view, request, company, config, body):
    user = request.user
    if not config.get("company") or user.pk not in config.get("operators", []):
        raise PermissionDenied("Tally mapping and posting permission required.")
    obj = get_object_or_404(owned(company, user), pk=body.get("id"))
    if obj.status != "Draft" or obj.version != body.get("version"):
        raise tally.Blocked("Bill changed or already attempted. Check history.")
    data, _ = validate(obj.data)
    bill = accounting(data, config, company, user)
    payload = [company.pk, user.pk, obj.pk, obj.version, bill]
    if body["action"] == "preview":
        tally.preflight(bill)
        return {"bill": bill, "token": signing.dumps(payload, salt=SALT)}
    if (body.get("confirmed") is not True or not isinstance(body.get("token"), str)
            or signing.loads(body["token"], salt=SALT, max_age=180) != payload):
        raise tally.Blocked("Preview the saved bill and confirm first.")
    tally.preflight(bill)
    buy = data["kind"] == "Purchase"
    meta = dict(actor=user, company=company, target_id=obj.pk, target_type=SCAN_BUY if buy else SCAN_SALE)
    fy = fiscal_year(data["date"])
    with transaction.atomic(durable=True):
        # Serialize claims without blocking foreign-key checks during finalization.
        type(company).objects.select_for_update(no_key=True).get(pk=company.pk)
        if view.access(request, company.pk)[1] != config:
            raise tally.Blocked("Mapping changed. Refresh and preview again.")
        locked = owned(company, user).select_for_update().get(pk=obj.pk)
        claims = AuditLog.objects.filter(
            company=company, action="tally.claimed", target_type__in=[SCAN_BUY] if buy else [SCAN_SALE, TARGET, SAMPLE_TARGET],
            after__reference__iexact=data["number"], after__fy=fy
        )
        if buy:
            # Legacy claims lack a party. Resolve it from the locked scan history.
            ids = ScannedBill.objects.filter(company=company, data__party__iexact=data["party"]).values("pk")
            claims = claims.filter(target_id__in=ids)
        if locked.status != "Draft" or locked.version != obj.version or claims.exists() or sync.claimed_source(company, bill):
            raise tally.Blocked("Already attempted or changed. Check Day Book and history.", "DUPLICATE_REFERENCE")
        locked.status, locked.destination = "Posting", bill["company"]
        locked.save(update_fields=["status", "destination", "updated_at"])
        record(**meta, action="tally.claimed", after={"party": data["party"], "reference": data["number"], "fy": fy,
                                                      "destination": bill["company"], "total": data["total"],
                                                      "entries": bill["entries"], **sync.evidence(bill, view.correlation)})
    try:
        voucher = sync.publish(meta, bill, view.correlation)
    except tally.Blocked:
        ScannedBill.objects.filter(pk=obj.pk, status="Posting").update(status="Check Tally")
        raise
    with transaction.atomic():
        locked.status, locked.voucher = "Posted", voucher
        locked.save(update_fields=["status", "voucher", "updated_at"])
        record(**meta, action="tally.posted", after={"voucher": voucher})
    return serialize(locked)


@method_decorator(never_cache, name="dispatch")
class ScanView(TallySalesView):
    def get(self, request, company_id):
        company, config = self.access(request, company_id)
        if request.query_params.get("masters") == "1":
            if request.user.pk not in config.get("operators", []) or not config.get("company"):
                raise PermissionDenied("No posting access.")
            try:
                tally.check_company(config["company"])
                rows = tally.collection("Ledger", config["company"])
                return Response({kind: sorted({r.get("NAME") or r.findtext("NAME") for r in rows
                    if r.findtext("PARENT") == group and (r.get("NAME") or r.findtext("NAME"))})
                    for kind, group in [("Sales", "Sundry Debtors"), ("Purchase", "Sundry Creditors")]})
            except tally.Blocked as exc:
                return self.failure(exc)
        page = Paginator(owned(company, request.user).order_by("-updated_at", "-pk"), 100).get_page(
            request.query_params.get("page", 1))
        rows = [serialize(x) for x in page]
        for row in rows:
            row["reasons"] = pilot_reasons(row["data"], config)
        return Response({"company": config.get("company"), "code": company.code,
                         "can_reconcile": request.user.is_superuser and request.user.pk in config.get("operators", []),
                         "education": education_mode(config),
                         "enabled": request.user.pk in config.get("operators", [])
                         and (not education_mode(config) or request.user.is_superuser),
                         "rows": rows, "page": page.number, "pages": page.paginator.num_pages})

    def post(self, request, company_id):
        company, config = self.access(request, company_id)
        body = request.data
        if not isinstance(body, dict):
            return Response({"detail": "Invalid bill."}, status=400)
        action = body.get("action")
        try:
            if action == "scan":
                try:
                    result = invoice_ocr.scan(request.FILES.get("file"), own_company_names=(
                        company.code, company.legal_name, company.display_name))
                except (ValueError, InvalidOperation) as exc:
                    # OCR already returns safe, user-facing explanations for file and
                    # server dependency failures. Preserve those instead of hiding
                    # the cause behind the generic invoice validation response below.
                    return Response({"detail": str(exc)}, status=400)
                if result.get("extra_bills"):
                    raise ValueError("Multiple invoices detected. Upload one bill per file.")
                return Response(result)
            if body.get("id") is not None and (type(body["id"]) is not int or not 0 < body["id"] < 2**63):
                raise ValueError("Invalid bill ID.")
            if action == "save":
                row = save_draft(company, request.user, body)
                return Response({**row, "reasons": pilot_reasons(row["data"], config)})
            if action == "reconcile" and body.get("id"):
                if not request.user.is_superuser or request.user.pk not in config.get("operators", []):
                    raise PermissionDenied("A mapped administrator is required.")
                obj = get_object_or_404(owned(company, request.user), pk=body["id"])
                if (obj.status not in ("Posting", "Check Tally") or obj.version != body.get("version")
                        or not obj.destination or obj.destination != config.get("company")):
                    raise tally.Blocked("Check destination and refresh history.")
                data, _ = validate(obj.data)
                claims = AuditLog.objects.filter(company=company, target_id=obj.pk, action="tally.claimed",
                    target_type=SCAN_BUY if data["kind"] == "Purchase" else SCAN_SALE,
                    after__destination=obj.destination, after__reference=data["number"])
                evidence = list(claims.values_list("after", flat=True)[:2])
                if len(evidence) != 1 or not evidence[0].get("entries"):
                    raise tally.Blocked("Missing original ledger evidence. Review Day Book manually.")
                voucher = tally.verify_existing(dict(data, company=obj.destination, reference=data["number"],
                                                     entries=evidence[0]["entries"]))
                with transaction.atomic():
                    current = ScannedBill.objects.select_for_update().get(pk=obj.pk)
                    if current.status != obj.status or current.version != obj.version:
                        raise tally.Blocked("Status changed. Refresh history.")
                    current.status, current.voucher = "Posted", voucher
                    current.save(update_fields=["status", "voucher", "updated_at"])
                    record(actor=request.user, company=company, target_id=obj.pk,
                           target_type=SCAN_BUY if data["kind"] == "Purchase" else SCAN_SALE,
                           action="tally.reconciled", after={"voucher": voucher})
                return Response(serialize(current))
            if action in ("preview", "post") and body.get("id"):
                return Response(transfer(self, request, company, config, body))
            raise ValueError("Unknown scanner action.")
        except IntegrityError:
            return Response({"detail": "Bill already saved or changed. Check history."}, status=409)
        except tally.Blocked as exc:
            return self.failure(exc)
        except signing.BadSignature:
            return Response({"detail": "Preview expired. Review again."}, status=400)
        except (ValueError, InvalidOperation) as exc:
            return Response({"detail": "Invalid input. Check invoice fields, totals and file format."}, status=400)
