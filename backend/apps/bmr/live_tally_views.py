from datetime import date

from django.conf import settings
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from apps.audit.models import AuditLog
from apps.audit.services import record

from . import live_tally as live, tally_sales as tally
from .views import _get_company_for_page_access


def requested_day(raw):
    try:
        day = date.fromisoformat(raw)
        if day.isoformat() != raw:
            raise ValueError
        return day
    except (TypeError, ValueError):
        raise ValidationError({"date": "Use YYYY-MM-DD."})


def number(raw, default, minimum, maximum):
    try:
        result = int(raw) if raw is not None else default
        if not minimum <= result <= maximum:
            raise ValueError
        return result
    except (ValueError, TypeError):
        raise ValidationError("Invalid pagination value.")


def page(rows, params):
    offset = number(params.get("offset"), 0, 0, 1_000_000)
    limit = number(params.get("limit"), 100, 1, 200)
    return {"results": rows[offset:offset + limit], "total": len(rows),
            "next_offset": offset + limit if offset + limit < len(rows) else None}


def tally_company_name(company):
    # Tally Settings stores an exact, administrator-selected destination per
    # ERP company. Prefer it so separate ERP companies can each connect to
    # their own open Tally company without changing company master data.
    mapping = getattr(company, "tallymapping", None)
    if mapping is not None:
        name = mapping.destination
    else:
        names = settings.TALLY_COMPANY_NAMES
        if not isinstance(names, dict):
            raise tally.Blocked("Tally company mapping is invalid.", "CONNECTION_CONFIGURATION")
        name = names.get(company.code, company.legal_name)
    if not isinstance(name, str) or not name.strip():
        raise tally.Blocked("Tally company name is invalid.", "CONNECTION_CONFIGURATION")
    configured = settings.TALLY_COMPANY_NAMES.get(company.code)
    if configured and name != configured:
        raise tally.Blocked("The saved mapping differs from the configured Tally company.", "COMPANY_MISMATCH")
    return name.strip()


@method_decorator(never_cache, name="dispatch")
class LiveTallyView(APIView):
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "head", "options"]

    def get(self, request, company_id, resource, master_id=None):
        if not (request.user.is_superuser or getattr(request.user, "page_access_configured", False)):
            raise PermissionDenied("Live Tally page access must be explicitly configured.")
        company = _get_company_for_page_access(
            request, company_id, ("live_tally",))
        params = request.query_params
        try:
            expected = tally_company_name(company)
            info = live.verify_company(expected)
            if resource == "company":
                event = record(actor=request.user, company=company, action="tally.connection.refreshed",
                               target_type="tally.connection", target_id=company.pk,
                               after={"company": info["Name"]})
                return Response({"company": info, "read_only": True, "connected_at": event.created_at})
            if resource in ("sales", "purchases"):
                start, end = requested_day(params.get("from")), requested_day(params.get("to"))
                if start > end or (end - start).days > 365:
                    raise ValidationError("Select a range of up to 366 days.")
                kind = "Sales" if resource == "sales" else "Purchase"
                rows = live.voucher_report(expected, kind, start, end)
                term = (params.get("search") or "").strip().casefold()
                rows = [r for r in rows if not term or term in " ".join(str(v or "") for v in r.values()).casefold()]
                return Response(page(rows, params))
            if resource in ("groups", "ledgers"):
                kind = "Group" if resource == "groups" else "Ledger"
                period = None
                if kind == "Ledger" and (params.get("from") or params.get("to")):
                    period = (requested_day(params.get("from")), requested_day(params.get("to")))
                    if period[0] > period[1]:
                        raise ValidationError("Start date must precede end date.")
                keys = ("Name", "Parent", "PrimaryGroup") if kind == "Group" else (
                    "Name", "Parent", "OpeningBalance", "ClosingBalance", "GSTIN")
                rows = [{key: live.value(row, key) for key in keys}
                        for row in live.export(kind, expected, period=period)]
                search = (params.get("search") or "").strip().casefold()
                parent = (params.get("parent") or "").strip().casefold()
                rows = [row for row in rows if (not search or search in " ".join(row.values()).casefold())
                        and (not parent or row["Parent"].casefold() == parent)]
                rows.sort(key=lambda row: row["Name"].casefold())
                return Response(page(rows, params))
            if resource == "vouchers":
                day = requested_day(params.get("date"))
                if master_id is not None:
                    detail = live.voucher_detail(expected, day, master_id)
                    types = {}
                    if detail["type"].casefold() not in ("sales", "purchase"):
                        types = {live.value(r, "Name"): live.value(r, "Parent")
                                 for r in live.export("Voucher Type", expected)}
                    kind = live.voucher_base_type(detail["type"], types)
                    if kind in ("sales", "purchase"):
                        record(actor=request.user, company=company, action=f"tally.{kind}.previewed",
                               target_type="tally.voucher", target_id=master_id,
                               after={"company": expected, "date": day.isoformat(),
                                      "number": detail["number"], "kind": detail["type"]})
                    return Response(detail)
                rows = live.voucher_day(expected, day)
                search = (params.get("search") or "").strip().casefold()
                kind = (params.get("type") or "").strip().casefold()
                rows = [row for row in rows if (not kind or row["type"].casefold() == kind)
                        and (not search or search in " ".join(row.values()).casefold())]
                rows.sort(key=lambda row: (row["number"], row["id"]))
                return Response(page(rows, params))
            return Response({"detail": "Unknown resource."}, status=404)
        except tally.Blocked as exc:
            last_success = None
            if resource == "company":
                last_success = AuditLog.objects.filter(company=company, target_type="tally.connection",
                    action="tally.connection.refreshed", outcome="success").order_by("-pk").first()
                record(actor=request.user, company=company, action="tally.connection.refreshed",
                       target_type="tally.connection", target_id=company.pk,
                       after={"company": expected, "category": exc.category}, outcome="failure")
            status = 404 if exc.category == "VOUCHER_NOT_FOUND" else 503
            message = str(exc)
            if exc.category in ("CONNECTION_FAILED", "CONNECTION_TIMEOUT"):
                message = (f"Cannot reach production Tally ERP 9. Open {expected} "
                           "on the Django server and check the local Tally connection."
                           if exc.category == "CONNECTION_FAILED" else
                           "Production Tally timed out. Check Tally and retry.")
            return Response({"detail": message, "category": exc.category,
                             **({"connected_at": last_success.created_at if last_success else None}
                                if resource == "company" else {})}, status=status)
