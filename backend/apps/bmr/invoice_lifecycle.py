"""Controlled changes to saved invoice documents."""
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import AuditLog
from apps.audit.services import record
from apps.companies.models import Company
from apps.sales_orders.models import SalesOrder
from .dispatch_invoice import matches_order, valid_dispatch_invoice
from .models import DispatchRecord, DocumentRevision, OrderDocumentRecord
from .views import BMR_EDIT, BATCH_PLANS_EDIT, _get_company_for_page_access


def snapshot(doc):
    return {"data": doc.data, "status": doc.status, "version": doc.version}


def protected(company, doc):
    claims = AuditLog.objects.filter(company=company, action="tally.claimed")
    return (claims.filter(after__source__id=doc.pk).exists()
            or claims.filter(target_type="tally.sales.invoice", target_id=doc.pk).exists()
            or DispatchRecord.objects.filter(company=company, order_id=doc.order_id).exists())


def require_mutable(company, doc):
    if doc.is_locked or doc.status == "CANCELLED" or protected(company, doc):
        raise PermissionDenied("Invoice is locked or has dispatch or posting evidence. Request reconciliation.")


def archive(doc, actor, reason):
    DocumentRevision.objects.create(company=doc.company, kind="invoice", document_id=doc.pk,
        version=doc.version, payload={"data": doc.data, "order_id": doc.order_id,
        "batch_no": doc.batch_no, "state": doc.status}, actor=actor, reason=reason)


class InvoiceLifecycleView(APIView):
    permission_classes = [IsAuthenticated]

    def company(self, request, company_id, edit=False):
        return _get_company_for_page_access(request, company_id, ("invoices",), edit=edit,
            legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT))

    def get(self, request, company_id, document_id):
        company = self.company(request, company_id)
        doc = get_object_or_404(OrderDocumentRecord, company=company, pk=document_id, doc_type="INVOICE")
        return Response(dict(snapshot(doc), id=doc.pk, editable=not (
            doc.is_locked or doc.status == "CANCELLED" or protected(company, doc))))

    def change(self, request, company_id, document_id, action):
        company = self.company(request, company_id, edit=True)
        body = request.data
        if not isinstance(body, dict):
            raise ValidationError("Invalid request.")
        reason = body.get("reason", "")
        if not isinstance(reason, str) or not 1 <= len(reason.strip()) <= 1000:
            raise ValidationError({"reason": "Enter a reason of up to 1000 characters."})
        reason = reason.strip()
        with transaction.atomic():
            Company.objects.select_for_update(no_key=True).get(pk=company.pk)
            doc = get_object_or_404(OrderDocumentRecord.objects.select_for_update(),
                                     company=company, pk=document_id, doc_type="INVOICE")
            if type(body.get("version")) is not int or body["version"] != doc.version:
                return Response({"detail": "Invoice changed. Reload before continuing."}, status=409)
            before = snapshot(doc)
            if action == "correction":
                if not (doc.is_locked or protected(company, doc)):
                    raise ValidationError("Use the unposted invoice actions.")
                record(actor=request.user, company=company, action="invoice.reconciliation_required",
                    target_type="invoice", target_id=doc.pk, before=before,
                    after={"status": doc.status}, reason=reason, outcome="pending")
                return Response({"detail": "Reconciliation requested. Invoice remains locked."}, status=201)
            require_mutable(company, doc)
            if action == "edit":
                data = body.get("data")
                if not valid_dispatch_invoice(data):
                    raise ValidationError("Check invoice lines, taxes and totals.")
                if data["invoice_no"] != doc.data.get("invoice_no"):
                    raise ValidationError("Invoice number cannot change.")
                if not doc.order_id.startswith("direct-invoice-"):
                    order = get_object_or_404(SalesOrder, company=company, pk=doc.order_id)
                    if not matches_order(data, order):
                        raise ValidationError("Invoice must match confirmed order terms.")
                new_data, status, event = data, doc.status, "invoice.edited"
            elif action == "delete":
                new_data, status, event = doc.data, "CANCELLED", "invoice.deleted"
            elif action == "submit" and doc.status == "SAVED":
                new_data, status, event = doc.data, "PENDING", "invoice.submitted"
            elif action == "approve" and doc.status == "PENDING":
                if not request.user.is_superuser:
                    raise PermissionDenied("An ERP administrator must approve this invoice.")
                new_data, status, event = doc.data, "COMPLETED", "invoice.approved"
            else:
                raise ValidationError("Invalid invoice action or state.")
            archive(doc, request.user, reason)
            doc.data, doc.status = new_data, status
            doc.version += 1
            doc.save(update_fields=["data", "status", "version", "updated_at"])
            record(actor=request.user, company=company, action=event, target_type="invoice",
                   target_id=doc.pk, before=before, after=snapshot(doc), reason=reason)
        return Response(dict(snapshot(doc), id=doc.pk))

    def patch(self, request, company_id, document_id):
        return self.change(request, company_id, document_id, "edit")

    def delete(self, request, company_id, document_id):
        return self.change(request, company_id, document_id, "delete")

    def post(self, request, company_id, document_id):
        action = request.data.get("action") if isinstance(request.data, dict) else None
        if action not in ("submit", "approve", "correction"):
            raise ValidationError("Invalid invoice action.")
        return self.change(request, company_id, document_id, action)


class InvoiceAuditView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id):
        company = _get_company_for_page_access(request, company_id, ("invoices",), edit=True,
                                               legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT))
        if not request.user.is_superuser:
            raise PermissionDenied("Administrator access is required for audit history.")
        rows = AuditLog.objects.filter(company=company).filter(
            target_type__in=["invoice", "tally.sales.invoice", "tally.mapping", "tally.connection",
                             "tally.voucher", "tally.scan.sales", "tally.scan.purchase", "tally.review",
                             "tally.validation", "tally.education.bank", "scanned.bill"])
        params = request.query_params
        for param, field in (("action", "action"), ("module", "module"), ("record", "target_id")):
            if params.get(param):
                if param == "record" and not params[param].isascii() or (
                        param == "record" and not params[param].isdigit()):
                    raise ValidationError("Invalid record ID.")
                rows = rows.filter(**{field: params[param]})
        if params.get("search"):
            from django.db.models import Q
            q = params["search"][:120]
            rows = rows.filter(Q(username_snapshot__icontains=q) | Q(action__icontains=q)
                               | Q(reason__icontains=q))
        from .live_tally_views import number
        offset = number(params.get("offset"), 0, 0, 1_000_000)
        limit = number(params.get("limit"), 50, 1, 200)
        return Response({"count": rows.count(), "results": list(rows.order_by("-pk").values(
            "id", "actor_id", "username_snapshot", "ip_address", "action", "target_type",
            "target_id", "module", "before", "after", "reason", "outcome", "created_at")[offset:offset + limit])})
