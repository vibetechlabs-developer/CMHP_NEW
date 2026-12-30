"""Company-scoped read model over the existing append-only claims."""
import re

from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import OuterRef, Q, Subquery
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from apps.audit.models import AuditLog
from apps.audit.services import record
from .tally_views import TallySettingsView, TARGET, SAMPLE_TARGET
from . import tally_sales as tally
from .tally_policy import source
from .tally_sales import Blocked

BUY = "tally.scan.purchase"
TARGETS = (TARGET, SAMPLE_TARGET, BUY, "tally.scan.sales", "tally.education.bank")
STATES = {"tally.claimed": "Unverified", "tally.posted": "Posted",
          "tally.failed": "Unverified", "tally.reconciled": "Reconciled"}


def claims(company):
    return AuditLog.objects.filter(company=company, action="tally.claimed", target_type__in=TARGETS)


def describe(company, claim):
    data = claim.after
    events = list(AuditLog.objects.filter(company=company, target_type=claim.target_type,
                  target_id=claim.target_id, pk__gte=claim.pk, action__in=STATES).order_by("pk"))
    status = STATES[events[-1].action]
    proof = data.get("source")
    review = "Required" if status == "Unverified" else "Matched"
    if proof:
        try:
            if source(company, proof["id"])[2] != proof:
                review = "Source changed"
        except (Blocked, KeyError, ValueError, TypeError):
            review = "Source changed"
    elif claim.target_type == TARGET or not data.get("correlation_id"):
        review = "Legacy review"
    decisions = AuditLog.objects.filter(company=company, target_type="tally.review", target_id=claim.pk,
                                         action__in=["tally.requested", "tally.approved"]).order_by("pk")
    return dict(id=claim.pk, company=company.code, fy=data.get("fy"), reference=data.get("reference"),
                party=data.get("party"), amount=data.get("total"), kind=data.get("kind") or ("Purchase" if claim.target_type == BUY else "Sales"),
                status=status, voucher=events[-1].after.get("voucher"), reconciliation=review,
                can_verify=claim.target_type == TARGET and status == "Unverified" and bool(data.get("entries")),
                correlation_id=data.get("correlation_id"), timestamp=claim.created_at,
                attempts=[dict(event=e.action, timestamp=e.created_at, category=e.after.get("category"),
                               cause=e.after.get("cause")) for e in events],
                reviews=[dict(event=e.action, ticket=e.after["ticket"], timestamp=e.created_at) for e in decisions])


@method_decorator(never_cache, name="dispatch")
class History(TallySettingsView):
    http_method_names = ["get", "head", "options"]

    def get(self, request, company_id):
        company = self.company(request, company_id)
        p = request.query_params
        qs = claims(company)
        if p.get("q"):
            term = p["q"].strip()[:120]
            qs = qs.filter(Q(after__reference__icontains=term) | Q(after__party__icontains=term)
                           | Q(after__correlation_id__icontains=term))
        if p.get("fy"):
            if not re.fullmatch("[0-9]{4}", p["fy"]):
                raise ValidationError("Use the starting year.")
            qs = qs.filter(after__fy=int(p["fy"]))
        if p.get("kind"):
            if p["kind"] == "Sales":
                qs = qs.filter(target_type__in=[TARGET, SAMPLE_TARGET, "tally.scan.sales"])
            elif p["kind"] == "Purchase":
                qs = qs.filter(target_type=BUY)
            else:
                qs = qs.filter(target_type="tally.education.bank", after__kind=p["kind"])
        if p.get("status"):
            latest = AuditLog.objects.filter(company=company, target_type=OuterRef("target_type"),
                target_id=OuterRef("target_id"), action__in=STATES).order_by("-pk")
            qs = qs.annotate(last=Subquery(latest.values("action")[:1])).filter(
                last__in=[k for k, v in STATES.items() if v == p["status"]])
        page = Paginator(qs.order_by("-pk"), 20).get_page(p.get("page", 1))
        return Response(dict(page=page.number, pages=page.paginator.num_pages, count=page.paginator.count,
                             results=[describe(company, row) for row in page]))


class AdjustmentReview(TallySettingsView):
    http_method_names = ["post", "options"]

    def post(self, request, company_id):
        company = self.company(request, company_id)
        body = request.data
        if (not isinstance(body, dict) or type(body.get("claim")) is not int
                or not 0 < body["claim"] < 2**63 or not isinstance(body.get("ticket"), str)
                or not re.fullmatch("[A-Z0-9-]{3,48}", body["ticket"])):
            raise ValidationError("Use a claim ID and finance ticket code.")
        if body.get("action") == "verify":
            claim = get_object_or_404(claims(company), pk=body["claim"], target_type=TARGET)
            if request.user.pk == claim.actor_id:
                raise PermissionDenied("An independent administrator must verify the voucher.")
            data = claim.after
            from .live_tally_views import tally_company_name
            if (not data.get("entries") or data.get("destination") != tally_company_name(company)
                    or not all(data.get(k) for k in ("date", "reference", "party", "total"))):
                raise ValidationError("Original evidence is incomplete. Review Day Book manually.")
            bill = dict(company=data["destination"], date=data["date"], reference=data["reference"],
                        party=data["party"], total=data["total"], entries=data["entries"], kind="Sales")
            try:
                voucher = tally.verify_existing(bill)
            except Blocked as exc:
                return self.failure(exc)
            with transaction.atomic():
                type(company).objects.select_for_update(no_key=True).get(pk=company.pk)
                latest = AuditLog.objects.filter(company=company, target_type=TARGET,
                    target_id=claim.target_id, action__in=STATES).order_by("-pk").first()
                if latest and latest.action in ("tally.posted", "tally.reconciled"):
                    raise ValidationError("This voucher has already been verified.")
                record(actor=request.user, company=company, target_type=TARGET, target_id=claim.target_id,
                       action="tally.reconciled", after={"voucher": voucher, "ticket": body["ticket"],
                       "correlation_id": self.correlation}, reason="Verified against live Tally Day Book")
            return Response({"event": "tally.reconciled", "voucher": voucher})
        with transaction.atomic():
            type(company).objects.select_for_update(no_key=True).get(pk=company.pk)
            claim = get_object_or_404(claims(company), pk=body["claim"])
            meta = dict(company=company, target_type="tally.review", target_id=claim.pk)
            prior = AuditLog.objects.filter(**meta, after__ticket=body["ticket"]).order_by("-pk").first()
            if body.get("action") == "request" and not prior:
                action = "tally.requested"
            elif body.get("action") == "approve" and prior and prior.action == "tally.requested":
                if request.user.pk in (prior.actor_id, claim.actor_id):
                    raise PermissionDenied("Independent reviewer required.")
                action = "tally.approved"
            else:
                raise ValidationError("Check ticket and review stage.")
            record(**meta, actor=request.user, action=action, after={"ticket": body["ticket"],
                   "correlation_id": self.correlation})
        return Response({"event": action, "correlation_id": self.correlation})
