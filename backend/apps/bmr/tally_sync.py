from decimal import InvalidOperation
from uuid import uuid4

from django.db import transaction
from django.utils import timezone
from rest_framework.response import Response

from apps.audit.services import record
from apps.audit.models import AuditLog
from . import tally_sales as tally
from .tally_policy import source


class Diagnostics:
    def initial(self, request, *args, **kwargs):
        self.correlation = str(uuid4())
        super().initial(request, *args, **kwargs)

    def failure(self, exc, status=409):
        return Response({"detail": str(exc), "category": exc.category}, status=status)

    def finalize_response(self, request, response, *args, **kwargs):
        if isinstance(response.data, dict) and (response.status_code >= 400 or response.data.get("category")):
            response.data.update(correlation_id=self.correlation, timestamp=timezone.now().isoformat())
            if response.data.get("category"):
                key = "detail" if response.status_code >= 400 else "message"
                response.data[key] = f"{response.data[key]} [{response.data['category']} · {self.correlation}]"
        return super().finalize_response(request, response, *args, **kwargs)


def evidence(bill, correlation):
    return dict(correlation_id=correlation, party=bill["party"], kind=bill.get("kind", "Sales"),
                source=bill.get("source"), approval=bill.get("approval"), date=bill["date"])


def claimed_source(company, bill):
    proof = bill.get("source")
    return bool(proof and AuditLog.objects.filter(company=company, action="tally.claimed",
                                                  after__source__id=proof["id"]).exists())


def publish(meta, bill, correlation):
    # The durable claim has already committed. Rollback here must never release it.
    started = False
    try:
        with transaction.atomic():
            if bill.get("source"):
                proof = bill["source"]
                if source(meta["company"], proof["id"], lock=True)[2] != proof:
                    raise tally.Blocked("Source changed.")
            started = True
            return tally.publish(bill)
    except (tally.Blocked, InvalidOperation) as exc:
        cause = getattr(exc, "category", "VERIFICATION_FAILED")
        category = cause if cause in ("VOUCHER_REJECTED", "VERIFICATION_FAILED") else "IMPORT_UNCERTAIN"
        if not started:
            category = "RECONCILIATION_REQUIRED"
        record(**meta, action="tally.failed", outcome="failure", after={"category": category, "cause": cause,
                                                     "correlation_id": correlation})
        raise tally.Blocked("Posting unverified. Check Day Book. Retry blocked.", category) from exc
