"""Explicitly isolated Tally.ERP 9 educational actions. Uploads never post."""
import hashlib
from datetime import date
from decimal import InvalidOperation

from django.core import signing
from django.db import IntegrityError, transaction
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.audit.models import AuditLog
from apps.audit.services import record
from . import invoice_ocr, tally_sales as tally, tally_sync as sync
from .demo_statement import statement
from .models import ScannedBill, TallyMapping
from .scanned_invoices import accounting, clean, education_mode, number, save_draft, transfer, validate
from .tally_views import LEDGER_GROUPS, TallySalesView, TallySettingsView, fiscal_year

TEST = "CMHP PHARMA TEST"
BANK = "tally.education.bank"
SALT = "cmhp.education.bank.v1"


class EducationSettings(TallySettingsView):
    educational = True
    def company(self, request, company_id):
        company = super().company(request, company_id)
        from django.conf import settings
        mapping = TallyMapping.objects.filter(company=company).first()
        config = mapping.config() if mapping else settings.TALLY_SALES.get(company.code, {})
        if not education_mode({"company": TEST}) or config.get("company") not in (None, "", TEST):
            raise PermissionDenied("Use an isolated local ERP company with Educational mode enabled.")
        if request.method == "POST" and (not isinstance(request.data, dict) or request.data.get("company") != TEST):
            raise PermissionDenied("Only CMHP PHARMA TEST can be mapped here.")
        return company

    def get(self, request, company_id):
        self.company(request, company_id)
        try:
            tally.check_company(TEST)
        except tally.Blocked as exc:
            return self.failure(exc)
        response = super().get(request, company_id)
        if response.data.get("companies") != [TEST]:
            return self.failure(tally.Blocked("Open only CMHP PHARMA TEST."))
        return response


def bank_voucher(raw):
    kind = raw["kind"]
    day = date.fromisoformat(raw["date"])
    if (kind not in ("Receipt", "Payment", "Contra") or day.day not in (1, 2)
            or fiscal_year(day.isoformat()) != 2026):
        raise tally.Blocked("Use Receipt, Payment or Contra on day 1 or 2 of FY 2026–27.")
    direction = raw["direction"]
    if direction not in ("in", "out") or (kind != "Contra" and (kind == "Receipt") != (direction == "in")):
        raise tally.Blocked("Check voucher type and withdrawal or deposit.")
    party = clean(raw["party"], "counter ledger")
    bank = clean(raw["bank"], "bank ledger")
    total = number(raw["total"], "amount")
    if total <= 0 or total != tally.money(total) or party.casefold() == bank.casefold():
        raise tally.Blocked("Use distinct ledgers and a positive amount with up to two decimals.")
    signed = total if direction == "in" else -total
    return dict(company=TEST, kind=kind, date=day.isoformat(), reference=clean(raw["reference"], "reference"),
                narration=clean(raw.get("narration", ""), "narration", 300, True),
                party=party, total=f"{total:.2f}", entries=[
                    dict(role="party", ledger=party, amount=f"{signed:.2f}"),
                    dict(role="bank", ledger=bank, amount=f"{-signed:.2f}")])


def bank_transfer(view, request, company, config, body):
    bill = bank_voucher(body["bank"])
    payload = [company.pk, request.user.pk, config, bill]
    key = [bill["entries"][1]["ledger"].casefold(), bill["reference"].casefold(), fiscal_year(bill["date"])]
    target = int(hashlib.sha256(repr(key).encode()).hexdigest()[:15], 16)
    meta = dict(company=company, actor=request.user, target_type=BANK, target_id=target)
    events = AuditLog.objects.filter(company=company, target_type=BANK, target_id=target)
    if body["action"] == "verify":
        claim = events.filter(action="tally.claimed").first()
        if not claim or claim.after["bill"] != bill:
            raise tally.Blocked("No matching original bank claim.")
        voucher = tally.verify_existing(bill)
        with transaction.atomic():
            type(company).objects.select_for_update(no_key=True).get(pk=company.pk)
            if events.filter(action="tally.failed").exists() and not events.filter(action="tally.reconciled").exists():
                record(**meta, action="tally.reconciled", after={"voucher": voucher})
        return {"voucher": voucher, "status": "Posted"}
    if events.exists():
        raise tally.Blocked("Bank reference already attempted. Verify in Day Book.", "DUPLICATE_REFERENCE")
    if body["action"] == "preview":
        tally.preflight(bill)
        return {"bill": bill, "token": signing.dumps(payload, salt=SALT)}
    if (body.get("confirmed") is not True or not isinstance(body.get("token"), str)
            or signing.loads(body["token"], salt=SALT, max_age=180) != payload):
        raise tally.Blocked("Preview again and confirm the bank voucher.")
    tally.preflight(bill)
    with transaction.atomic(durable=True):
        type(company).objects.select_for_update(no_key=True).get(pk=company.pk)
        if view.access(request, company.pk)[1] != config or events.exists():
            raise tally.Blocked("Mapping changed or already attempted. Verify in Day Book.")
        record(**meta, action="tally.claimed", after=dict(
            bill=bill, destination=TEST, reference=bill["reference"], fy=key[-1], total=bill["total"],
            **sync.evidence(bill, view.correlation)))
    voucher = sync.publish(meta, bill, view.correlation)
    record(**meta, action="tally.posted", after={"voucher": voucher})
    return {"voucher": voucher, "status": "Posted"}


@method_decorator(never_cache, name="dispatch")
class EducationView(TallySalesView):
    educational = True
    http_method_names = ["post", "options"]

    def post(self, request, company_id):
        company, config = self.access(request, company_id)
        body = request.data
        if not isinstance(body, dict):
            return Response({"detail": "Invalid request."}, status=400)
        action = body.get("action")
        try:
            if action == "statement":
                try:
                    return Response({"rows": statement(request.FILES.get("file"), body.get("password", ""))})
                except ValueError as error:
                    return Response({"detail": str(error) if type(error) is ValueError else "Check the statement format."}, status=400)
            if action == "scan":
                data = invoice_ocr.scan(request.FILES.get("file"), own_company_names=(
                    company.code, company.legal_name, company.display_name))
                if data.get("extra_bills"):
                    raise tally.Blocked("Upload one bill at a time.")
                return Response(data)
            if not (education_mode(config) and request.user.is_active and request.user.is_superuser
                    and request.user.pk in config.get("operators", [])):
                raise PermissionDenied("A mapped Educational administrator for CMHP PHARMA TEST is required.")
            if action == "connect":
                tally.check_company(TEST)
                masters = tally.collection("Ledger", TEST)
                return Response({"company": TEST, "mapping": {k: config[k] for k in LEDGER_GROUPS if k in config}, "ledgers": [
                    {"name": m.get("NAME") or m.findtext("NAME"), "group": m.findtext("PARENT")} for m in masters
                    if m.get("NAME") or m.findtext("NAME")]})
            if action not in ("preview", "post", "verify"):
                raise ValueError
            if isinstance(body.get("bank"), dict):
                return Response(bank_transfer(self, request, company, config, body))
            if action == "preview":
                data, key = validate(body.get("bill"))
                bill = accounting(data, config, company, request.user)
                tally.preflight(bill)
                saved = ScannedBill.objects.filter(company=company, fingerprint=key).first()
                if saved:
                    if saved.status != "Draft" or saved.creator_id != request.user.pk or saved.data != data:
                        raise tally.Blocked("Existing draft or posting. Check Scan Bill history.", "DUPLICATE_REFERENCE")
                    identity = {"id": saved.pk, "version": saved.version}
                else:
                    row = save_draft(company, request.user, {"bill": data})
                    identity = {"id": row["id"], "version": row["version"]}
                return Response({**identity, **transfer(self, request, company, config, dict(action=action, **identity))})
            if type(body.get("id")) is not int or not 0 < body["id"] < 2**63 or action != "post":
                raise ValueError
            return Response(transfer(self, request, company, config, body))
        except tally.Blocked as exc:
            return self.failure(exc)
        except signing.BadSignature:
            return Response({"detail": "Expired or invalid preview. Preview again."}, status=400)
        except IntegrityError:
            return Response({"detail": "Duplicate draft. Check history."}, status=409)
        except (ValueError, TypeError, AttributeError, KeyError, InvalidOperation) as exc:
            # The OCR scanner raises safe, actionable ValueError messages for
            # unsupported files, missing server OCR dependencies and PDF limits.
            # Preserve those for scan requests instead of hiding them behind a
            # generic invoice validation message.
            detail = str(exc) if action == "scan" and type(exc) is ValueError else None
            return Response({"detail": detail or "Check file format, dates, fields and totals."}, status=400)

