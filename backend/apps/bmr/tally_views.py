from decimal import InvalidOperation

from django.conf import settings
from django.core import signing
from django.db import transaction, IntegrityError
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import AuditLog
from apps.audit.services import record
from apps.companies.models import CompanyMembership
from . import tally_sales as tally
from . import tally_sync as sync
from .tally_policy import issued, source as invoice_source
from .models import TallyMapping
from .views import _get_company_for_page_access, BMR_EDIT, BATCH_PLANS_EDIT

TARGET = "tally.sales.invoice"
SALT = "cmhp.tally.sales.preview"


SAMPLE_TARGET = "tally.sales.sample"


def sample_allowed(user, config):
    return (getattr(settings, "TALLY_LOCAL_SAMPLE", False) and settings.DEBUG
            and getattr(user, "is_superuser", False) and user.pk in config.get("operators", [])
            and config.get("company") == "CMHP PHARMA TEST" and config.get("sales") == "Sales Account")


def sample_bill(data, config):
    qty, rate = data.get("qty"), data.get("rate")
    if not all(type(n) is int and 1 <= n <= 100 for n in (qty, rate)):
        raise tally.Blocked("Use whole numbers from 1 to 100 for the sample quantity and rate.")
    reference = "CMHP-DEMO-001"
    sheet = {"invoice_no": reference, "company_name": "CMHP PHARMA TEST",
             "consignee_name": "XYZ Medical", "invoice_date": "2026-04-01",
             "lines": [{"description": "TEST PRODUCT 001", "qty": qty, "rate": rate}]}
    bill = tally.invoice({"sheetData": sheet, "invoice_no": reference, "total": qty * rate},
                         "XYZ Medical", config)
    bill["sample"] = {"qty": qty, "rate": rate}
    return bill


def events(company, doc_id, target=TARGET):
    return AuditLog.objects.filter(company=company, target_type=target, target_id=doc_id)


@method_decorator(never_cache, name="dispatch")
class TallySalesView(sync.Diagnostics, APIView):
    permission_classes = [IsAuthenticated]

    def access(self, request, company_id):
        company = _get_company_for_page_access(request, company_id, ("invoices",), edit=True,
                                               legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT))
        mapping = TallyMapping.objects.filter(company=company).first()
        config = mapping.config() if mapping else settings.TALLY_SALES.get(company.code, {})
        destination = config.get("company")
        if destination and config.get("operators"):
            others = TallyMapping.objects.exclude(company=company)
            fallback_codes = [code for code, value in settings.TALLY_SALES.items()
                              if code != company.code and value.get("company", "").strip().casefold()
                              == destination.strip().casefold()]
            if (others.filter(destination__iexact=destination).exists()
                    or type(company).objects.filter(code__in=fallback_codes)
                    .exclude(pk__in=others.values("company_id")).exists()):
                raise PermissionDenied("Conflicting Tally company mappings. Contact an administrator.")
        return company, config

    def get(self, request, company_id):
        company, config = self.access(request, company_id)
        destination = config.get("company")
        diagnostic = not destination and settings.DEBUG
        result = {"code": company.code, "company": destination,
                  "enabled": bool(destination and request.user.pk in config.get("operators", []))}
        try:
            tally.check_company("CMHP PHARMA TEST" if diagnostic else destination)
        except tally.Blocked as exc:
            return Response(dict(result, ready=False, message=str(exc), category=exc.category))
        if diagnostic:
            return Response(dict(result, ready=False, message="Connected to CMHP PHARMA TEST. No ERP company mapping. Read only."))
        if sample_allowed(request.user, config):
            result["sample"] = True
            last = events(company, company.pk, SAMPLE_TARGET).order_by("-pk").first()
            if last:
                result["sample_result"] = ("Verified sample voucher " + last.after["voucher"]
                                           if last.action == "tally.posted" else "Check Day Book before any further action.")
        return Response(dict(result, ready=True, message="Tally company verified."))

    def post(self, request, company_id):
        company, config = self.access(request, company_id)
        if not config.get("company") or request.user.pk not in config.get("operators", []):
            raise PermissionDenied("Tally posting is not configured for this operator.")
        data = request.data
        if not isinstance(data, dict):
            return Response({"detail": "Invalid request."}, status=400)
        demo = data.get("sample") is True
        if demo and not sample_allowed(request.user, config):
            raise PermissionDenied("Sample vouchers are restricted to the local test company.")
        if not demo and (type(data.get("id")) is not int or not 0 < data["id"] < 2**63):
            return Response({"detail": "Select a saved invoice."}, status=400)
        doc_id = company.pk if demo else data["id"]
        target = SAMPLE_TARGET if demo else TARGET
        previous = events(company, doc_id, target).order_by("-pk").first()
        if previous:
            message = ("Already posted"
                       if previous.action == "tally.posted" else "Posting attempted. Check Tally Day Book.")
            return self.failure(tally.Blocked(message, "DUPLICATE_REFERENCE"))
        try:
            if demo:
                revision = None
                bill = sample_bill(data, config)
            else:
                rev, bill = issued(company, doc_id, config)
                revision = rev.pk
            payload = [company.pk, request.user.pk, target, revision, bill]
            if data.get("action") == "preview":
                tally.preflight(bill)
                return Response({"bill": bill, "token": signing.dumps(payload, salt=SALT)})
            if (data.get("action") != "post" or not isinstance(data.get("token"), str)
                    or signing.loads(data["token"], salt=SALT, max_age=180) != payload):
                raise tally.Blocked("Preview again before posting.")
            tally.preflight(bill)
        except tally.Blocked as exc:
            return self.failure(exc)
        except (ValueError, InvalidOperation, TypeError, AttributeError, KeyError, signing.BadSignature):
            return Response({"detail": "Invalid invoice or expired preview. Review again."}, status=400)

        # Commit a durable claim before any network write. Never retry an uncertain import.
        meta = {"target_type": target, "target_id": doc_id, "actor": request.user, "company": company}
        with transaction.atomic(durable=True):
            type(company).objects.select_for_update(no_key=True).get(pk=company.pk)
            if self.access(request, company_id)[1] != config:
                return Response({"detail": "Mapping changed. Preview again."}, status=409)
            if sync.claimed_source(company, bill) or events(company, doc_id, target).exists() or AuditLog.objects.filter(
                company=company, target_type__in=[TARGET, SAMPLE_TARGET, "tally.scan.sales"], action="tally.claimed",
                after__reference__iexact=bill["reference"], after__fy=fiscal_year(bill["date"])
            ).exists():
                return self.failure(tally.Blocked("Already attempted. Check Day Book.", "DUPLICATE_REFERENCE"))
            record(**meta, action="tally.claimed", after={
                "reference": bill["reference"], "fy": fiscal_year(bill["date"]),
                "revision": revision, "destination": bill["company"], "total": bill["total"],
                **sync.evidence(bill, self.correlation)})
        try:
            number = sync.publish(meta, bill, self.correlation)
        except tally.Blocked as exc:
            return self.failure(exc, 502)
        with transaction.atomic():
            record(**meta, action="tally.posted", after={"voucher": number})
        return Response({"voucher": number})


@method_decorator(never_cache, name="dispatch")
class TallySalesEligibilityView(TallySalesView):
    """Read-only dispatch eligibility for a persisted invoice document ID."""
    http_method_names = ["get", "head", "options"]

    def get(self, request, company_id, document_id):
        company, config = self.access(request, company_id)
        if not config.get("company") or request.user.pk not in config.get("operators", []):
            raise PermissionDenied("Tally posting is not configured for this operator.")
        previous = events(company, document_id).order_by("-pk").first()
        if previous:
            reason = ("This invoice was already posted to Tally." if previous.action == "tally.posted"
                      else "A posting was attempted. Check Tally Day Book before retrying.")
            return Response({"eligible": False, "reason": reason})
        try:
            invoice_source(company, document_id)
        except (tally.Blocked, KeyError, TypeError, ValueError):
            return Response({"eligible": False, "reason": (
                "No current confirmed dispatch evidence for this completed invoice. "
                "Confirm dispatch and check the saved invoice.")})
        return Response({"eligible": True, "reason": "Confirmed dispatch evidence found. Preview will validate finance and ledgers."})


LIVE_SALES_COMPANY = "CMHP PRIVATE LIMITED"


class LiveTallySalesView(TallySalesView):
    """Live workspace using the existing production preview and posting controls."""

    def access(self, request, company_id):
        company, config = super().access(request, company_id)
        if config.get("company") != LIVE_SALES_COMPANY:
            raise PermissionDenied("Configure the exact live Tally company before continuing.")
        if getattr(settings, "TALLY_PORT", 9000) != 9000:
            raise PermissionDenied("Live Tally requires the local endpoint on port 9000.")
        return company, config

    def get(self, request, company_id):
        company, config = TallySalesView.access(self, request, company_id)
        if config.get("company") != LIVE_SALES_COMPANY:
            return Response({"ready": False, "enabled": False, "category": "COMPANY_MISMATCH",
                             "message": "Configure CMHP PRIVATE LIMITED as the Tally destination."})
        if getattr(settings, "TALLY_PORT", 9000) != 9000:
            return Response({"ready": False, "enabled": False, "category": "CONNECTION_CONFIGURATION",
                             "message": "Live Tally requires the local endpoint on port 9000."})
        raw = request.query_params.get("invoice_id")
        if raw is None:
            return super().get(request, company_id)
        if not raw.isascii() or not raw.isdecimal() or len(raw) > 18 or int(raw) < 1:
            return Response({"detail": "Select a saved invoice."}, status=400)
        if request.user.pk not in config.get("operators", []):
            raise PermissionDenied("Tally posting is not configured for this operator.")
        previous = events(company, int(raw)).order_by("-pk").first()
        if previous:
            if previous.action == "tally.posted":
                return Response({"status": "posted", "reason": "Already verified in Tally.",
                                 "voucher": (previous.after or {}).get("voucher")})
            return Response({"status": "failed", "reason": "Posting was attempted. Reconcile in Tally Day Book before any further action."})
        try:
            invoice_source(company, int(raw))
        except (tally.Blocked, KeyError, TypeError, ValueError):
            return Response({"status": "blocked", "reason": "No current confirmed dispatch evidence for this completed invoice."})
        return Response({"status": "pending", "reason": "Dispatch confirmed. Finance and Tally validation required."})

    def post(self, request, company_id):
        if not isinstance(request.data, dict) or "sample" in request.data:
            return Response({"detail": "Only saved ERP invoices are supported."}, status=400)
        return super().post(request, company_id)


def fiscal_year(day):
    return int(day[:4]) - (int(day[5:7]) < 4)


LEDGER_GROUPS = {
    "input_cgst": ("Duties & Taxes",), "input_sgst": ("Duties & Taxes",), "input_igst": ("Duties & Taxes",),
    "sales": ("Sales Accounts",), "purchase": ("Purchase Accounts",),
    "cgst": ("Duties & Taxes",), "sgst": ("Duties & Taxes",), "igst": ("Duties & Taxes",),
    "packing": ("Indirect Incomes", "Sales Accounts", "Direct Incomes"),
    "rounding": ("Indirect Expenses", "Indirect Incomes"),
}


def ledger_options(destination):
    tally.check_company(destination)
    rows = tally.collection("Ledger", destination)
    return {key: sorted({x.get("NAME") or x.findtext("NAME") for x in rows
                         if x.findtext("PARENT") in groups and (x.get("NAME") or x.findtext("NAME"))})
            for key, groups in LEDGER_GROUPS.items()}


def operators(company, admin):
    users = dict(CompanyMembership.objects.filter(
        company=company, is_active=True, user__is_active=True
    ).values_list("user_id", "user__username"))
    users[admin.pk] = admin.username
    return users


@method_decorator(never_cache, name="dispatch")
class TallySettingsView(sync.Diagnostics, APIView):
    permission_classes = [IsAuthenticated]

    def company(self, request, company_id):
        if not request.user.is_active or not request.user.is_superuser:
            raise PermissionDenied("Only an ERP administrator can change Tally settings.")
        return _get_company_for_page_access(request, company_id, ("invoices",), edit=True,
                                            legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT))

    def get(self, request, company_id):
        company = self.company(request, company_id)
        mapping = TallyMapping.objects.filter(company=company).first()
        config = mapping.config() if mapping else settings.TALLY_SALES.get(company.code, {})
        result = {"code": company.code, "current": config, "version": mapping.version if mapping else 0,
                  "users": operators(company, request.user), "companies": [], "options": {}}
        try:
            rows = tally.collection("Company")
            names = [x.get("NAME") or x.findtext("NAME") for x in rows]
            result["companies"] = [name for name in names if name]
            if len(names) == 1 and names[0]:
                result["options"] = ledger_options(names[0])
            else:
                result["warning"] = "Open exactly one company in Tally and refresh."
        except tally.Blocked as exc:
            result.update(warning=str(exc), category=exc.category)
        return Response(result)

    def post(self, request, company_id):
        company = self.company(request, company_id)
        data = request.data
        if not isinstance(data, dict):
            return Response({"detail": "Invalid settings."}, status=400)
        destination = data.get("company")
        selected = data.get("operators", [])
        if not isinstance(destination, str) or not 0 < len(destination.strip()) <= 255:
            return Response({"detail": "Select the Tally company."}, status=400)
        if not isinstance(selected, list) or any(type(x) is not int for x in selected):
            return Response({"detail": "Invalid operators."}, status=400)
        ledgers = {k: data.get(k) for k in LEDGER_GROUPS if data.get(k)}
        if selected:
            if data.get("confirm") is not True or not ledgers.get("sales"):
                return Response({"detail": "Select a sales ledger and confirm posting access."}, status=400)
        try:
            if ledgers or selected:
                options = ledger_options(destination)
                if any(v not in options[k] for k, v in ledgers.items()) or len(set(ledgers.values())) != len(ledgers):
                    raise tally.Blocked("Select distinct valid ledgers and check their groups.")
            elif data.get("disable") is not True:
                tally.check_company(destination)
        except tally.Blocked as exc:
            return self.failure(exc)
        try:
            with transaction.atomic():
                type(company).objects.select_for_update().get(pk=company.pk)
                current = TallyMapping.objects.filter(company=company).first()
                version = current.version if current else 0
                before = current.config() if current else settings.TALLY_SALES.get(company.code, {})
                if data.get("version") != version:
                    return Response({"detail": "Settings changed. Refresh and review."}, status=409)
                if data.get("disable") is True:
                    if selected or ledgers or destination != before.get("company"):
                        return Response({"detail": "Cannot disable a different mapping."}, status=400)
                    ledgers = {k: before[k] for k in LEDGER_GROUPS if before.get(k)}
                if set(selected) - operators(company, request.user).keys():
                    return Response({"detail": "Check active company members."}, status=400)
                mapping, _ = TallyMapping.objects.update_or_create(company=company, defaults={
                    "destination": destination, "ledgers": ledgers, "operators": sorted(set(selected)),
                    "version": version + 1})
                record(actor=request.user, company=company, action="tally.settings",
                       target_type="tally.mapping", target_id=company.pk, before=before, after=mapping.config())
        except IntegrityError:
            return Response({"detail": "Check if this Tally company is already mapped."}, status=409)
        return Response({"current": mapping.config(), "version": mapping.version})
