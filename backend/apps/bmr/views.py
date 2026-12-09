from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import models, transaction
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework import exceptions
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from django.utils import timezone
from apps.audit.services import record
from apps.batch_plans.models import BatchPlan
from apps.batch_plans.views import _get_company_for_action
from apps.bmr.dispatch_invoice import valid_dispatch_invoice
from apps.bmr.models import (
    BatchManufacturingRecord,
    BMRLine,
    BMRDocument,
    ProductionOrderStatus,
    OrderDocumentRecord,
    OrderDispatchAuditLog,
    DispatchRecord,
)
from apps.bmr.serializers import (
    BMRLineSerializer,
    BMRLineUpdateSerializer,
    BMRSerializer,
    BMRDocumentSerializer,
    ProductionOrderStatusSerializer,
    OrderDocumentRecordSerializer,
    OrderDispatchAuditLogSerializer,
    DispatchRecordSerializer,
)
from apps.bmr.services import create_bmr, update_bmr_line
from apps.common.errors import translate_django_validation_error
from apps.companies.models import Company
from apps.companies.services import active_companies_for_user
from apps.permissions.services import user_has_page_access, user_has_permission
from apps.quality.models import BatchQualityCase, BatchQualityDecision, QcSlipRecord, COADocumentAttachment, FinishedGoodsAllocation
from apps.formulas.models import Formula
from apps.sales_orders.models import SalesOrder

BMR_VIEW = "bmr.view"
BMR_CREATE = "bmr.create"
BMR_EDIT = "bmr.edit"
BATCH_PLANS_VIEW = "batch_plans.view"
BATCH_PLANS_EDIT = "batch_plans.edit"
FORMULAS_VIEW = "formulas.view"
BATCH_QUALITY_QA_RELEASE = "batch_quality.qa_release"
BATCH_QUALITY_VIEW = "batch_quality.view"


def _get_company_for_action_any(request, company_id, *permitted_codes):
    """Unknown/inactive company or no active membership -> 404;
    membership present but none of the permitted codes held -> 403 naming them.
    Superusers holding company membership or active staff are permitted.
    """
    user = request.user
    if not user or not user.is_authenticated:
        raise exceptions.NotAuthenticated("Authentication credentials were not provided.")
    company = active_companies_for_user(user).filter(pk=company_id).first()
    if company is None and (user.is_superuser or user.is_staff):
        company = Company.objects.filter(pk=company_id, is_active=True).first()
    if company is None:
        raise exceptions.NotFound("Company not found.")
    if user.is_superuser:
        return company
    if permitted_codes:
        if not any(user_has_permission(user, company, code) for code in permitted_codes):
            raise exceptions.PermissionDenied(
                f"One of the following permission(s) is required: {', '.join(permitted_codes)}."
            )
    return company


def _require_configured_page_access(user, page_keys, *, edit=False):
    if getattr(user, "is_superuser", False):
        return
    if getattr(user, "page_access_configured", False):
        if not any(user_has_page_access(user, pk, edit=edit) for pk in page_keys):
            action = "edit" if edit else "view"
            raise exceptions.PermissionDenied(
                f"You do not have {action} permission for this resource."
            )


def _get_company_for_page_access(request, company_id, page_keys, *, edit=False, legacy_codes=()):
    user = request.user
    if getattr(user, "page_access_configured", False) and not getattr(user, "is_superuser", False):
        _require_configured_page_access(user, page_keys, edit=edit)
        company = active_companies_for_user(user).filter(pk=company_id).first()
        if company is None:
            raise exceptions.NotFound("Company not found.")
        return company
    return _get_company_for_action_any(request, company_id, *legacy_codes)


@method_decorator(never_cache, name="dispatch")
class BMRForPlanView(APIView):
    """GET: the BMR of a batch plan (404 if none yet) - `bmr.view`.
    POST: create it from the requirement preview - `bmr.create` plus
    `batch_plans.view` and `formulas.view` (the preview reads the pinned revision).
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, company_id, plan_id):
        company = _get_company_for_action(request, company_id, BMR_VIEW, BATCH_PLANS_VIEW)
        plan = get_object_or_404(BatchPlan, pk=plan_id, company=company)
        bmr = BatchManufacturingRecord.objects.filter(batch_plan=plan).first()
        if bmr is None:
            raise exceptions.NotFound("No batch manufacturing record has been created for this batch plan yet.")
        return Response(BMRSerializer(bmr).data)

    def post(self, request, company_id, plan_id):
        company = _get_company_for_action(request, company_id, BMR_CREATE, BATCH_PLANS_VIEW, FORMULAS_VIEW)
        try:
            bmr = create_bmr(actor=request.user, company=company, batch_plan_id=plan_id)
        except DjangoValidationError as exc:
            raise translate_django_validation_error(exc) from exc
        return Response(BMRSerializer(BatchManufacturingRecord.objects.get(pk=bmr.pk)).data, status=201)


@method_decorator(never_cache, name="dispatch")
class BMRLineDetailView(APIView):
    """PATCH one slip line's free-text fields - `bmr.view` and `bmr.edit`.
    Required quantities cannot be changed through this endpoint.
    """

    permission_classes = [IsAuthenticated]

    def patch(self, request, company_id, bmr_id, line_id):
        company = _get_company_for_action(request, company_id, BMR_VIEW, BMR_EDIT)
        bmr = get_object_or_404(BatchManufacturingRecord, pk=bmr_id, company=company)
        serializer = BMRLineUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        expected_version = data.pop("expected_version")
        try:
            line = update_bmr_line(actor=request.user, bmr=bmr, line_id=line_id, expected_version=expected_version, data=data)
        except DjangoValidationError as exc:
            raise translate_django_validation_error(exc) from exc
        return Response(BMRLineSerializer(BMRLine.objects.get(pk=line.pk)).data)


@method_decorator(never_cache, name="dispatch")
class BMRDocumentListCreateView(APIView):
    """GET / POST endpoints for full persistent BMR documents in PostgreSQL DB.
    Enforces authentication, company membership, and role-based permissions.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, company_id=None):
        user = request.user
        if company_id:
            company = _get_company_for_page_access(
                request,
                company_id,
                ("production", "quality_assurance", "quality_control", "records"),
                edit=False,
                legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW),
            )
            qs = BMRDocument.objects.filter(company=company)
        else:
            _require_configured_page_access(
                user,
                ("production", "quality_assurance", "quality_control", "records"),
                edit=False,
            )
            user_companies = active_companies_for_user(user)
            if not user_companies.exists():
                return Response({"found": False, "data": None, "document": None})
            qs = BMRDocument.objects.filter(company__in=user_companies)

        order_id = request.query_params.get("orderId") or request.query_params.get("order_id")
        batch_no = request.query_params.get("batchNo") or request.query_params.get("batch_no")
        bmr_type = (request.query_params.get("type") or request.query_params.get("bmrType") or "").lower()

        if order_id:
            qs = qs.filter(order_id=str(order_id))
        elif batch_no:
            qs = qs.filter(batch_no=str(batch_no))

        if bmr_type:
            qs = qs.filter(bmr_type=bmr_type)

        doc = qs.first()
        if doc:
            return Response({"found": True, "data": doc.data, "document": BMRDocumentSerializer(doc).data})
        return Response({"found": False, "data": None, "document": None})

    def post(self, request, company_id=None):
        _require_configured_page_access(request.user, ("production",), edit=True)
        payload = request.data or {}
        order_id = str(payload.get("orderId") or payload.get("order_id") or "")
        batch_no = str(payload.get("batchNo") or payload.get("batch_no") or "")
        bmr_type = str(payload.get("bmrType") or payload.get("type") or "drops").lower()
        data = payload.get("data") or {}
        is_draft = bool(payload.get("isDraft") or payload.get("is_draft", True))

        cid = company_id or payload.get("companyId") or payload.get("company_id")
        if not cid:
            user_companies = active_companies_for_user(request.user)
            if user_companies.count() == 1:
                cid = user_companies.first().id
            else:
                return Response({"error": "companyId is required for BMR document persistence"}, status=400)

        company = _get_company_for_page_access(
            request,
            cid,
            ("production",),
            edit=True,
            legacy_codes=(BMR_EDIT, BMR_CREATE, BATCH_PLANS_EDIT),
        )

        if not order_id and not batch_no:
            return Response({"error": "orderId or batchNo is required"}, status=400)

        if order_id and ProductionOrderStatus.objects.filter(
            company=company, order_id=str(order_id), dispatch_status="YES", is_locked=True
        ).exists():
            return Response(
                {"error": "This order has been dispatched and its BMR is locked in Records. Return to Production to edit."},
                status=403,
            )

        with transaction.atomic():
            doc = None
            if order_id:
                doc = BMRDocument.objects.select_for_update().filter(company=company, order_id=order_id, bmr_type=bmr_type).first()
            if not doc and batch_no:
                doc = BMRDocument.objects.select_for_update().filter(company=company, batch_no=batch_no, bmr_type=bmr_type).first()

            if doc:
                doc.data = data
                doc.batch_no = batch_no or doc.batch_no
                doc.order_id = order_id or doc.order_id
                doc.is_draft = is_draft
                doc.company = company
                doc.save()
            else:
                doc = BMRDocument.objects.create(
                    company=company,
                    order_id=order_id,
                    batch_no=batch_no,
                    bmr_type=bmr_type,
                    data=data,
                    is_draft=is_draft,
                )

            record(
                actor=request.user,
                action="bmr_document.saved",
                target_type="BMRDocument",
                target_id=doc.id,
                company=company,
                after={"order_id": order_id, "batch_no": batch_no, "is_draft": is_draft, "bmr_type": bmr_type},
            )

        return Response(
            {
                "success": True,
                "savedAt": doc.updated_at.isoformat(),
                "document": BMRDocumentSerializer(doc).data,
            },
            status=200,
        )


@method_decorator(never_cache, name="dispatch")
class BMRDocumentDetailView(APIView):
    """GET / PUT / DELETE for specific order BMR document."""

    permission_classes = [IsAuthenticated]

    def get(self, request, order_id, company_id=None):
        user = request.user
        if company_id:
            company = _get_company_for_page_access(
                request,
                company_id,
                ("production", "quality_assurance", "quality_control", "records"),
                edit=False,
                legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW),
            )
            qs = BMRDocument.objects.filter(company=company, order_id=str(order_id))
        else:
            _require_configured_page_access(
                user,
                ("production", "quality_assurance", "quality_control", "records"),
                edit=False,
            )
            user_companies = active_companies_for_user(user)
            if not user_companies.exists():
                return Response({"found": False, "data": None, "document": None})
            qs = BMRDocument.objects.filter(company__in=user_companies, order_id=str(order_id))

        bmr_type = (request.query_params.get("type") or request.query_params.get("bmrType") or "").lower()
        batch_no = request.query_params.get("batchNo") or request.query_params.get("batch_no")

        if bmr_type:
            qs = qs.filter(bmr_type=bmr_type)

        doc = qs.first()
        if not doc and batch_no:
            qs_batch = BMRDocument.objects.filter(batch_no=str(batch_no))
            if company_id:
                qs_batch = qs_batch.filter(company=company)
            else:
                qs_batch = qs_batch.filter(company__in=user_companies)
            if bmr_type:
                qs_batch = qs_batch.filter(bmr_type=bmr_type)
            doc = qs_batch.first()

        if doc:
            return Response({"found": True, "data": doc.data, "document": BMRDocumentSerializer(doc).data})
        return Response({"found": False, "data": None, "document": None})


@method_decorator(never_cache, name="dispatch")
class ProductionOrderStatusListCreateView(APIView):
    """GET: list all production statuses for a company.
    POST: upsert the production status for an order.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, company_id=None):
        user = request.user
        if company_id:
            company = _get_company_for_page_access(
                request,
                company_id,
                ("production", "quality_assurance", "quality_control", "records", "dispatch", "invoices"),
                edit=False,
                legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW),
            )
            qs = ProductionOrderStatus.objects.filter(company=company)
        else:
            _require_configured_page_access(
                user,
                ("production", "quality_assurance", "quality_control", "records", "dispatch", "invoices"),
                edit=False,
            )
            user_companies = active_companies_for_user(user)
            qs = ProductionOrderStatus.objects.filter(company__in=user_companies)

        order_id = request.query_params.get("order_id") or request.query_params.get("orderId")
        if order_id:
            qs = qs.filter(order_id=str(order_id))
        return Response(ProductionOrderStatusSerializer(qs, many=True).data)

    def post(self, request, company_id=None):
        payload = request.data or {}
        order_id = str(payload.get("order_id") or payload.get("orderId") or "")
        if not order_id:
            return Response({"error": "order_id is required"}, status=400)

        # SECURITY RULE: Block direct qa_status modification via generic creation endpoint
        if "qa_status" in payload:
            raise exceptions.ValidationError(
                {"qa_status": "Direct modification of qa_status via production status endpoints is prohibited. QA batch release must be performed via the dedicated QA release workflow."}
            )

        cid = company_id or payload.get("company_id") or payload.get("companyId")
        if not cid:
            user_companies = active_companies_for_user(request.user)
            if user_companies.count() == 1:
                cid = user_companies.first().id
            else:
                return Response({"error": "company_id is required"}, status=400)

        company = _get_company_for_page_access(
            request,
            cid,
            ("production",),
            edit=True,
            legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
        )

        with transaction.atomic():
            obj, _ = ProductionOrderStatus.objects.update_or_create(
                company=company,
                order_id=order_id,
                defaults={
                    "order_reference": str(payload.get("order_reference") or payload.get("orderReference") or ""),
                    "batch_no": str(payload.get("batch_no") or ""),
                    "bmr_status": str(payload.get("bmr_status") or "NO"),
                    "production_status": str(payload.get("production_status") or "In Planning"),
                    "production_remark": str(payload.get("production_remark") or payload.get("remark") or ""),
                    "packaging_status": str(payload.get("packaging_status") or "Pending"),
                    "dispatch_status": str(payload.get("dispatch_status") or payload.get("dispatch") or "NO"),
                    "qa_remark": str(payload.get("qa_remark") or ""),
                },
            )
            record(
                actor=request.user,
                action="production_order.status_updated",
                target_type="ProductionOrderStatus",
                target_id=obj.id,
                company=company,
                after={"order_id": order_id, "production_status": obj.production_status, "packaging_status": obj.packaging_status},
            )
        return Response(ProductionOrderStatusSerializer(obj).data, status=200)


@method_decorator(never_cache, name="dispatch")
class ProductionOrderStatusDetailView(APIView):
    """PATCH: partially update one order's production status."""

    permission_classes = [IsAuthenticated]

    def get(self, request, order_id, company_id=None):
        user = request.user
        if company_id:
            company = _get_company_for_page_access(
                request,
                company_id,
                ("production", "quality_assurance", "quality_control", "records"),
                edit=False,
                legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW),
            )
            qs = ProductionOrderStatus.objects.filter(company=company, order_id=str(order_id))
        else:
            _require_configured_page_access(
                user,
                ("production", "quality_assurance", "quality_control", "records"),
                edit=False,
            )
            user_companies = active_companies_for_user(user)
            qs = ProductionOrderStatus.objects.filter(company__in=user_companies, order_id=str(order_id))

        obj = qs.first()
        if not obj:
            return Response({"found": False}, status=404)
        return Response({"found": True, "data": ProductionOrderStatusSerializer(obj).data})

    def patch(self, request, order_id, company_id=None):
        payload = request.data or {}

        # CRITICAL SECURITY RULE: Block direct qa_status modification via generic PATCH
        if "qa_status" in payload:
            raise exceptions.ValidationError(
                {"qa_status": "Direct modification of qa_status via generic PATCH is prohibited. QA batch release must be performed via the dedicated QA release workflow."}
            )

        cid = company_id or payload.get("company_id") or payload.get("companyId")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                ("production",),
                edit=True,
                legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
            )
        else:
            user_companies = active_companies_for_user(request.user)
            if user_companies.count() == 1:
                company = _get_company_for_page_access(
                    request,
                    user_companies.first().pk,
                    ("production",),
                    edit=True,
                    legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
                )
            else:
                return Response({"error": "company_id is required"}, status=400)

        with transaction.atomic():
            qs = ProductionOrderStatus.objects.select_for_update().filter(company=company, order_id=str(order_id))
            obj = qs.first()
            if obj and obj.dispatch_status == ProductionOrderStatus.DispatchStatus.YES and obj.is_locked:
                return Response(
                    {"error": "This order is dispatched and locked in Records. Return to Production to edit."},
                    status=403,
                )
            if not obj:
                obj = ProductionOrderStatus(
                    company=company,
                    order_id=str(order_id),
                )

            # Prevent dispatch without QA release
            dispatch_val = payload.get("dispatch_status") or payload.get("dispatch")
            if dispatch_val == "YES" and obj.qa_status != "RELEASED":
                raise exceptions.ValidationError(
                    {"dispatch_status": "Cannot dispatch order before QA release approval is granted."}
                )

            FIELD_MAP = {
                "bmr_status": "bmr_status",
                "production_status": "production_status",
                "production_remark": "production_remark",
                "remark": "production_remark",
                "packaging_status": "packaging_status",
                "dispatch_status": "dispatch_status",
                "dispatch": "dispatch_status",
                "batch_no": "batch_no",
                "order_reference": "order_reference",
            }
            before_snapshot = {
                "production_status": obj.production_status,
                "packaging_status": obj.packaging_status,
                "dispatch_status": obj.dispatch_status,
                "bmr_status": obj.bmr_status,
            }
            for src, dest in FIELD_MAP.items():
                if src in payload:
                    setattr(obj, dest, str(payload[src]))

            obj.save()
            after_snapshot = {
                "production_status": obj.production_status,
                "packaging_status": obj.packaging_status,
                "dispatch_status": obj.dispatch_status,
                "bmr_status": obj.bmr_status,
            }
            record(
                actor=request.user,
                action="production_order.patched",
                target_type="ProductionOrderStatus",
                target_id=obj.id,
                company=company,
                before=before_snapshot,
                after=after_snapshot,
            )

        return Response(ProductionOrderStatusSerializer(obj).data)


@method_decorator(never_cache, name="dispatch")
class ProductionOrderQaReleaseView(APIView):
    """Dedicated endpoint to execute authorized QA release for a production order.
    Requires BATCH_QUALITY_QA_RELEASE permission in the company.
    Validates QC approval before QA release.
    Records immutable audit log.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, company_id, order_id):
        company = _get_company_for_action_any(request, company_id, BATCH_QUALITY_QA_RELEASE)
        payload = request.data or {}
        outcome = str(payload.get("outcome") or payload.get("decision") or "RELEASED").upper()
        remarks = str(payload.get("remarks") or payload.get("reason") or "").strip()

        if outcome in ("REJECTED", "HOLD") and not remarks:
            raise exceptions.ValidationError({"remarks": "Remarks are mandatory for a rejection or hold decision."})

        if outcome not in ("RELEASED", "APPROVED", "REJECTED", "HOLD"):
            raise exceptions.ValidationError({"outcome": "Outcome must be one of RELEASED, APPROVED, REJECTED, HOLD."})

        normalized_outcome = "RELEASED" if outcome in ("RELEASED", "APPROVED") else ("REJECTED" if outcome == "REJECTED" else "HOLD")

        with transaction.atomic():
            obj, _ = ProductionOrderStatus.objects.select_for_update().get_or_create(
                company=company,
                order_id=str(order_id),
                defaults={
                    "order_reference": str(payload.get("order_reference") or ""),
                    "batch_no": str(payload.get("batch_no") or ""),
                },
            )

            # Validate that if releasing, QC is not rejected
            if normalized_outcome == "RELEASED":
                q_filters = models.Q()
                if obj.batch_no:
                    q_filters |= models.Q(batch_number_snapshot=obj.batch_no)
                if str(order_id).isdigit():
                    q_filters |= models.Q(batch_plan__sales_order_line__sales_order__id=int(order_id))
                elif obj.order_reference:
                    q_filters |= models.Q(batch_plan__sales_order_line__sales_order__reference=obj.order_reference)

                batch_case = BatchQualityCase.objects.filter(company=company).filter(q_filters).first() if q_filters else None
                if batch_case:
                    latest_qc = batch_case.decisions.filter(
                        decision_type=BatchQualityDecision.DecisionType.BATCH_QC
                    ).order_by("-decided_at", "-id").first()
                    if latest_qc and latest_qc.outcome != BatchQualityDecision.Outcome.APPROVED:
                        raise exceptions.ValidationError(
                            {"detail": f"QA release is allowed only when Batch QC is APPROVED. Current QC status: {latest_qc.outcome}."}
                        )

            prev_qa_status = obj.qa_status
            obj.qa_status = normalized_outcome
            obj.qa_remark = remarks
            obj.save()

            record(
                actor=request.user,
                action="production_order.qa_release",
                target_type="ProductionOrderStatus",
                target_id=obj.id,
                company=company,
                before={"qa_status": prev_qa_status},
                after={"qa_status": obj.qa_status, "outcome": normalized_outcome, "remarks": remarks},
            )

        return Response(ProductionOrderStatusSerializer(obj).data, status=200)


@method_decorator(never_cache, name="dispatch")
class OrderSendToRecordsActionView(APIView):
    """POST: Atomically move an order to Records.
    Validates that BMR and QC/COA are completed.
    Marks in_records=True, locks the order and all its production/QC documents,
    removes it from active Production, QC, QA and Orders list,
    and logs the action in the audit log.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, order_id, company_id=None):
        cid = company_id or request.data.get("company_id") or request.data.get("companyId")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                ("production", "records"),
                edit=True,
                legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
            )
        else:
            user_companies = active_companies_for_user(request.user)
            if user_companies.count() == 1:
                company = _get_company_for_page_access(
                    request,
                    user_companies.first().pk,
                    ("production", "records"),
                    edit=True,
                    legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
                )
            else:
                return Response({"error": "company_id is required"}, status=400)

        str_order_id = str(order_id).strip()
        pos = ProductionOrderStatus.objects.filter(company=company, order_id=str_order_id).first()

        # Idempotence: If already in records, succeed cleanly without duplicate actions
        if pos and (pos.in_records or pos.dispatch_status == ProductionOrderStatus.DispatchStatus.YES):
            return Response({
                "success": True,
                "message": f"Order #{str_order_id} is already in Records.",
                "sent_to_records_at": pos.sent_to_records_at.isoformat() if pos.sent_to_records_at else (pos.dispatched_at.isoformat() if pos.dispatched_at else None),
            }, status=200)

        # Look up sales order details
        so = None
        if str_order_id.isdigit():
            so = SalesOrder.objects.filter(company=company, id=int(str_order_id)).prefetch_related("lines").first()
        if not so and pos and pos.order_reference:
            so = SalesOrder.objects.filter(company=company, reference=pos.order_reference).prefetch_related("lines").first()

        product_type = "tablet"
        if so and so.lines.exists():
            first_line = so.lines.first()
            product_type = first_line.product_type_snapshot or "tablet"

        norm_type = product_type.lower().replace("-", "").replace(" ", "")
        requires_bmr = not any(k in norm_type for k in ["kit", "pill", "capsule"])

        pending = []
        if not pos or pos.production_status != "Completed":
            pending.append("Production not completed")
        if not pos or pos.packaging_status != "Completed":
            pending.append("Packaging not completed")

        # 1. Check BMR complete
        bmr_done = False
        if pos and pos.bmr_status == ProductionOrderStatus.BmrStatus.YES:
            bmr_done = True
        elif BMRDocument.objects.filter(company=company, order_id=str_order_id, is_draft=False).exists():
            bmr_done = True

        if requires_bmr and not bmr_done:
            pending.append("BMR not completed")

        # 2. Check QC / COA complete
        qc_done = False
        if pos and pos.qa_status in ("RELEASED", "APPROVED") and not pos.coa_returned:
            qc_done = True
        elif QcSlipRecord.objects.filter(company=company, order_id=str_order_id, status=QcSlipRecord.Status.COMPLETED).exists():
            qc_done = True
        elif OrderDocumentRecord.objects.filter(company=company, order_id=str_order_id, doc_type__in=[OrderDocumentRecord.DocType.COA, OrderDocumentRecord.DocType.ATTACHMENT_3], status=OrderDocumentRecord.Status.COMPLETED).exists():
            qc_done = True

        if not qc_done or (pos and pos.coa_returned):
            pending.append("COA pending")

        if pending:
            return Response({
                "error": f"Cannot move order to Records. Pending: {', '.join(pending)}.",
                "pending": pending,
            }, status=400)

        with transaction.atomic():
            now = timezone.now()
            batch_no = pos.batch_no if pos and pos.batch_no else (getattr(so.lines.first(), 'batch_number_snapshot', getattr(so.lines.first(), 'batch_no', '')) if so and so.lines.exists() else "")
            order_ref = pos.order_reference if pos and pos.order_reference else (so.reference if so else f"SO-{str_order_id}")

            pos.in_records = True
            pos.sent_to_records_at = now
            pos.sent_to_records_by = request.user
            pos.dispatch_status = ProductionOrderStatus.DispatchStatus.YES
            pos.dispatched_at = now
            pos.dispatched_by = request.user
            pos.is_locked = True
            pos.production_returned = False
            pos.save()

            # Update sales order stage
            if so:
                so.workflow_stage = "READY_TO_INVOICE"
                so.save(update_fields=["workflow_stage"])

            # Lock all documents for this order except invoice (which can be created later)
            OrderDocumentRecord.objects.filter(company=company, order_id=str_order_id).exclude(doc_type=OrderDocumentRecord.DocType.INVOICE).update(is_locked=True)

            # Create Audit Log
            OrderDispatchAuditLog.objects.create(
                company=company,
                order_id=str_order_id,
                order_reference=order_ref,
                action=OrderDispatchAuditLog.Action.SEND_TO_RECORDS,
                actor=request.user,
                actor_username=request.user.username,
                reason=request.data.get("reason") or "Order moved to Records dossier",
                metadata={"product_type": product_type, "batch_no": batch_no},
            )

        return Response({
            "success": True,
            "message": f"Order #{str_order_id} moved to Records successfully.",
            "sent_to_records_at": pos.sent_to_records_at.isoformat() if pos.sent_to_records_at else None,
            "dispatched_at": pos.dispatched_at.isoformat() if pos.dispatched_at else None,
        }, status=200)


@method_decorator(never_cache, name="dispatch")
class OrderDispatchActionView(OrderSendToRecordsActionView):
    """Backward-compatible alias for OrderSendToRecordsActionView."""
    pass


@method_decorator(never_cache, name="dispatch")
class OrderReturnToProductionActionView(APIView):
    """POST: Return an order from Records back to active Production.
    Unlocks BMR and production documents, marks order as in planning,
    and removes it from Records and Dispatch until re-dispatched.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, order_id, company_id=None):
        cid = company_id or request.data.get("company_id") or request.data.get("companyId")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                ("records", "production"),
                edit=True,
                legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
            )
        else:
            user_companies = active_companies_for_user(request.user)
            if user_companies.count() == 1:
                company = _get_company_for_page_access(
                    request,
                    user_companies.first().pk,
                    ("records", "production"),
                    edit=True,
                    legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
                )
            else:
                return Response({"error": "company_id is required"}, status=400)

        str_order_id = str(order_id).strip()
        pos = ProductionOrderStatus.objects.filter(company=company, order_id=str_order_id).first()
        if not pos:
            return Response({"error": f"Production order #{str_order_id} not found."}, status=404)

        if pos.physically_dispatched:
            return Response({
                "error": "This order has already been physically dispatched from the facility and cannot be returned to production."
            }, status=400)

        reason = request.data.get("reason") or "Returned to production for modifications"

        with transaction.atomic():
            now = timezone.now()
            pos.in_records = False
            pos.dispatch_status = ProductionOrderStatus.DispatchStatus.NO
            pos.production_status = "In Planning"
            pos.is_locked = False
            pos.production_returned = True
            pos.production_returned_at = now
            pos.production_returned_by = request.user
            pos.production_return_reason = reason
            pos.save()

            # Also update sales order if present
            so = None
            if str_order_id.isdigit():
                so = SalesOrder.objects.filter(company=company, id=int(str_order_id)).first()
            if not so and pos.order_reference:
                so = SalesOrder.objects.filter(company=company, reference=pos.order_reference).first()
            if so:
                so.workflow_stage = "PRODUCTION"
                so.save(update_fields=["workflow_stage"])

            # Unlock documents for editing
            OrderDocumentRecord.objects.filter(company=company, order_id=str_order_id).update(is_locked=False)
            BMRDocument.objects.filter(company=company, order_id=str_order_id).update(is_draft=True)

            OrderDispatchAuditLog.objects.create(
                company=company,
                order_id=str_order_id,
                order_reference=pos.order_reference,
                action=OrderDispatchAuditLog.Action.RETURN_TO_PRODUCTION,
                actor=request.user,
                actor_username=request.user.username,
                reason=reason,
                metadata={"previous_dispatch_at": pos.dispatched_at.isoformat() if pos.dispatched_at else None},
            )

        return Response({
            "success": True,
            "message": f"Order #{str_order_id} returned to Production successfully.",
        }, status=200)


@method_decorator(never_cache, name="dispatch")
class OrderBackToCoaActionView(APIView):
    """POST: Send an order's COA back to QC for revision.
    Unlocks QC/COA documents while keeping BMR and other attachments locked.
    Shows 'COA returned to QC' badge in Records until re-completed in QC.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, order_id, company_id=None):
        cid = company_id or request.data.get("company_id") or request.data.get("companyId")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                ("records", "quality_control", "quality_assurance"),
                edit=True,
                legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT, BATCH_QUALITY_VIEW),
            )
        else:
            user_companies = active_companies_for_user(request.user)
            if user_companies.count() == 1:
                company = _get_company_for_page_access(
                    request,
                    user_companies.first().pk,
                    ("records", "quality_control", "quality_assurance"),
                    edit=True,
                    legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT, BATCH_QUALITY_VIEW),
                )
            else:
                return Response({"error": "company_id is required"}, status=400)

        str_order_id = str(order_id).strip()
        pos = ProductionOrderStatus.objects.filter(company=company, order_id=str_order_id).first()
        if not pos:
            return Response({"error": f"Production order #{str_order_id} not found."}, status=404)

        reason = request.data.get("reason") or "Returned to QC for COA revision"

        with transaction.atomic():
            now = timezone.now()
            pos.coa_returned = True
            pos.coa_returned_at = now
            pos.coa_returned_by = request.user
            pos.coa_return_reason = reason
            pos.qa_status = "Pending"
            pos.save()

            so = None
            if str_order_id.isdigit():
                so = SalesOrder.objects.filter(company=company, id=int(str_order_id)).first()
            if not so and pos.order_reference:
                so = SalesOrder.objects.filter(company=company, reference=pos.order_reference).first()
            if so:
                so.workflow_stage = "QC_PENDING"
                so.save(update_fields=["workflow_stage"])

            # Unlock QC/COA documents
            OrderDocumentRecord.objects.filter(
                company=company, order_id=str_order_id, doc_type__in=["COA", "ATTACHMENT_2", "ATTACHMENT_3", "ATTACHMENT_5"]
            ).update(is_locked=False, status=OrderDocumentRecord.Status.PENDING)

            QcSlipRecord.objects.filter(company=company, order_id=str_order_id).update(status=QcSlipRecord.Status.PENDING)

            OrderDispatchAuditLog.objects.create(
                company=company,
                order_id=str_order_id,
                order_reference=pos.order_reference,
                action=OrderDispatchAuditLog.Action.BACK_TO_COA,
                actor=request.user,
                actor_username=request.user.username,
                reason=reason,
                metadata={"batch_no": pos.batch_no},
            )

        return Response({
            "success": True,
            "message": f"Order #{str_order_id} COA sent back to QC successfully.",
        }, status=200)


@method_decorator(never_cache, name="dispatch")
class RecordsOrderListView(APIView):
    """GET: List dispatched orders with complete metadata about Attachments 1-6, BMR, COA, Invoice.
    Optimized for fast performance with single-query prefetching and pagination.
    Shared by both Records and Dispatch pages.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, company_id=None):
        user = request.user
        cid = company_id or request.query_params.get("company_id")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                ("records", "dispatch", "invoices"),
                edit=False,
                legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW, "sales_orders.view", "batch_quality.view"),
            )
            comp_filter = models.Q(company=company)
        else:
            _require_configured_page_access(
                user,
                ("records", "dispatch", "invoices"),
                edit=False,
            )
            user_companies = active_companies_for_user(user)
            if user.is_superuser and not user_companies.exists():
                comp_filter = models.Q()
            else:
                comp_filter = models.Q(company__in=user_companies)

        try:
            # Sales orders in records / completed / dispatched
            dispatched_so_ids = list(
                SalesOrder.objects.filter(comp_filter).filter(
                    models.Q(workflow_stage__in=["DISPATCHED", "IN_RECORDS", "READY_TO_INVOICE", "QC_PASSED", "COMPLETED"]) |
                    models.Q(status__in=["DISPATCHED", "COMPLETED"])
                ).values_list("id", flat=True)
            )

            is_dispatch_path = "dispatch" in request.path
            if is_dispatch_path:
                records_filter = (
                    models.Q(dispatch_status=ProductionOrderStatus.DispatchStatus.YES) |
                    models.Q(in_records=True) |
                    models.Q(order_id__in=[str(i) for i in dispatched_so_ids])
                )
            else:
                records_filter = (
                    models.Q(in_records=True) |
                    models.Q(dispatch_status=ProductionOrderStatus.DispatchStatus.YES) |
                    models.Q(production_status="Completed") |
                    models.Q(order_id__in=[str(i) for i in dispatched_so_ids])
                )

            # Base queryset: orders in records
            qs = ProductionOrderStatus.objects.filter(
                comp_filter,
            ).filter(
                records_filter
            ).select_related("company", "dispatched_by", "sent_to_records_by").order_by(
                models.F("sent_to_records_at").desc(nulls_last=True),
                models.F("dispatched_at").desc(nulls_last=True),
                models.F("updated_at").desc(),
                "-id",
            )

            # Query Filters
            search = (request.query_params.get("search") or "").strip().lower()
            product_type_filter = (request.query_params.get("product_type") or request.query_params.get("type") or "ALL").strip().lower()
            coa_status_filter = (request.query_params.get("coa_status") or "").strip()
            date_from = request.query_params.get("date_from") or request.query_params.get("from_date") or request.query_params.get("dateFrom")
            date_to = request.query_params.get("date_to") or request.query_params.get("to_date") or request.query_params.get("dateTo")

            if coa_status_filter == "coa_returned":
                qs = qs.filter(coa_returned=True)

            if date_from:
                qs = qs.filter(
                    models.Q(sent_to_records_at__gte=f"{date_from} 00:00:00") |
                    models.Q(dispatched_at__gte=f"{date_from} 00:00:00")
                )
            if date_to:
                qs = qs.filter(
                    models.Q(sent_to_records_at__lte=f"{date_to} 23:59:59") |
                    models.Q(dispatched_at__lte=f"{date_to} 23:59:59")
                )

            # Materialize orders list to merge with SalesOrders and documents
            pos_list = list(qs)
        except Exception as e:
            import logging
            logging.getLogger(__name__).exception("Failed to query dispatched ProductionOrderStatus: %s", e)
            return Response({"count": 0, "results": []})
        if not pos_list:
            return Response({"count": 0, "results": []})

        try:
            order_ids = [p.order_id for p in pos_list]

            company_ids = {p.company_id for p in pos_list if p.company_id}
            ids = [int(value) for value in order_ids if value.isascii() and value.isdecimal() and len(value) <= 18]
            references = {value for p in pos_list for value in (p.order_id, p.order_reference) if value}
            sales_orders = SalesOrder.objects.filter(company_id__in=company_ids).filter(
                models.Q(id__in=ids) | models.Q(reference__in=references)
            ).select_related("company").prefetch_related("lines__product")
            so_by_id = {}
            so_by_ref = {}
            for so in sales_orders:
                so_by_id[(so.company_id, str(so.id))] = so
                so_by_ref[(so.company_id, so.reference)] = so
            from apps.sales_orders.views import official_order_batch_numbers, order_batch_numbers
            so_pks = [so.id for so in so_by_id.values() if so.company_id in company_ids]
            official_batches = {
                (cid, order_id): numbers
                for cid in company_ids
                for order_id, numbers in official_order_batch_numbers(
                    cid, [oid for oid in so_pks if so_by_id.get((cid, str(oid)))]
                ).items()
            }
            derived_batches = {
                (cid, order_id): bno
                for cid in company_ids
                for order_id, bno in order_batch_numbers(
                    cid, [oid for oid in so_pks if so_by_id.get((cid, str(oid)))]
                ).items()
            }
            order_ids = set(order_ids) | {key for _, key in so_by_id} | {key for _, key in so_by_ref}

            # Prefetch OrderDocumentRecord metadata
            docs_by_order = {}
            for doc in OrderDocumentRecord.objects.filter(company_id__in=company_ids, order_id__in=order_ids).exclude(
                models.Q(data={}) & (models.Q(file="") | models.Q(file__isnull=True))
            ).only(
                "id", "company_id", "order_id", "doc_type", "sub_type", "title", "status", "is_locked"
            ):
                docs_by_order.setdefault((doc.company_id, doc.order_id), []).append(doc)

            # Prefetch QcSlipRecord metadata
            qc_slips_by_order = {}
            for slip in QcSlipRecord.objects.filter(company_id__in=company_ids, order_id__in=order_ids).only(
                "id", "company_id", "order_id", "slip_kind", "sub_kind", "status"
            ):
                qc_slips_by_order.setdefault((slip.company_id, slip.order_id), []).append(slip)

            # Prefetch BMRDocument metadata
            bmr_by_order = {}
            for bmr in BMRDocument.objects.filter(company_id__in=company_ids, order_id__in=order_ids).exclude(data={}).only(
                "id", "company_id", "order_id", "batch_no", "bmr_type", "is_draft"
            ):
                bmr_by_order.setdefault((bmr.company_id, bmr.order_id), bmr)

            results = []
            for p in pos_list:
                so = so_by_id.get((p.company_id, p.order_id)) or so_by_ref.get((p.company_id, p.order_reference or p.order_id))
                if not so or so.reference.upper().startswith("SO-DEMO-"):
                    continue
                lines = list(so.lines.all())
                if any(line.product_name_snapshot.strip().lower().startswith("demo ") for line in lines):
                    continue
                first_line = lines[0] if lines else None

                # Product info
                product_name = first_line.product_name_snapshot if first_line and first_line.product_name_snapshot else (first_line.product.name if first_line and first_line.product else "—")
                product_code = first_line.product_code_snapshot if first_line and first_line.product_code_snapshot else (first_line.product.code if first_line and first_line.product else "")
                product_type = (first_line.product_type_snapshot or first_line.product.product_type) if first_line else ""
                batch_numbers = official_batches.get((p.company_id, so.id), [])
                fallback_batch = derived_batches.get((p.company_id, so.id)) or f"BAT-{so.reference}"
                batch_no = p.batch_no or (", ".join(batch_numbers) if batch_numbers else fallback_batch)
                batch_size = f"{first_line.quantity} {getattr(first_line, 'sales_uom_name_snapshot', '') or getattr(first_line, 'sales_uom_code_snapshot', '') or ''}".strip() if first_line else "—"
                company_name = getattr(p.company, 'display_name', getattr(p.company, 'name', getattr(p.company, 'code', 'CMHP'))) if p.company else (getattr(so.company, 'display_name', getattr(so.company, 'name', getattr(so.company, 'code', 'CMHP'))) if so and so.company else "CMHP")

                norm_type = product_type.lower().replace("-", "").replace(" ", "")
                norm_filter = product_type_filter.replace("-", "").replace(" ", "")
                if product_type_filter != "all" and norm_filter not in norm_type:
                    continue

                if search:
                    text = f"{so.reference} {so.id} {product_name} {product_code} {batch_no} {' '.join(batch_numbers)}".lower()
                    if search not in text:
                        continue

                # Determine documents presence
                order_keys = [(p.company_id, key) for key in dict.fromkeys((str(so.id), so.reference, p.order_id))]
                order_docs = [doc for key in order_keys for doc in docs_by_order.get(key, [])]
                order_qc_slips = [slip for key in order_keys for slip in qc_slips_by_order.get(key, [])]
                bmr_doc = next((bmr_by_order[key] for key in order_keys if key in bmr_by_order), None)

                formula_exists = Formula.objects.filter(company_id=p.company_id, product=first_line.product).exists() if (first_line and first_line.product) else False
                is_prod_completed = p.production_status == "Completed" or p.dispatch_status == ProductionOrderStatus.DispatchStatus.YES or p.in_records
                is_pkg_completed = p.packaging_status == "Completed" or p.dispatch_status == ProductionOrderStatus.DispatchStatus.YES or p.in_records

                # Attachment 1 (RM Requisition Slip)
                att1 = next((d for d in order_docs if d.doc_type == OrderDocumentRecord.DocType.ATTACHMENT_1), None)
                att1_exists = bool(att1) or formula_exists or is_prod_completed
                att1_data = {
                    "exists": att1_exists,
                    "id": att1.id if att1 else None,
                    "title": att1.title if att1 and att1.title else "RM Requisition Slip",
                    "doc_type": "ATTACHMENT_1",
                    "sub_type": att1.sub_type if att1 else "",
                }

                # Attachment 2 (Test Request / Receipt)
                att2_docs = [d for d in order_docs if d.doc_type == OrderDocumentRecord.DocType.ATTACHMENT_2]
                att2_slips = [s for s in order_qc_slips if s.slip_kind == "test_request" and s.sub_kind in ("bulk", "before_filter", "")]

                is_mt = "mothertincture" in norm_type or "mt" in norm_type
                if is_mt:
                    items = [
                        {"title": "Test Request (Before Filter)", "sub_type": "before_filter", "doc_type": "ATTACHMENT_2", "exists": any(d.sub_type == "before_filter" for d in att2_docs) or any(s.sub_kind == "before_filter" for s in att2_slips) or is_prod_completed},
                        {"title": "Test Request (After Filter)", "sub_type": "after_filter", "doc_type": "ATTACHMENT_5", "exists": any(d.doc_type == "ATTACHMENT_5" and d.sub_type == "after_filter" for d in order_docs) or any(s.slip_kind == "test_request" and s.sub_kind == "after_filter" for s in order_qc_slips) or is_pkg_completed},
                    ]
                    items = [item for item in items if item["exists"]]
                    att2_data = {
                        "exists": bool(items),
                        "has_multiple": True,
                        "items": items,
                        "title": "Test Request (Before / After Filter)",
                    }
                else:
                    att2_exists = bool(att2_docs) or bool(att2_slips) or is_prod_completed
                    att2_data = {
                        "exists": att2_exists,
                        "id": att2_docs[0].id if att2_docs else (att2_slips[0].id if att2_slips else None),
                        "title": "Test Request (Bulk)",
                        "doc_type": "ATTACHMENT_2",
                        "sub_type": att2_docs[0].sub_type if att2_docs else (att2_slips[0].sub_kind if att2_slips else ""),
                    }

                # Attachment 3 (Bulk Release Slip)
                att3_doc = next((d for d in order_docs if d.doc_type == OrderDocumentRecord.DocType.ATTACHMENT_3), None)
                att3_slip = next((s for s in order_qc_slips if s.slip_kind == "bulk_release"), None)
                att3_exists = bool(att3_doc) or bool(att3_slip) or is_prod_completed
                att3_data = {
                    "exists": att3_exists,
                    "id": att3_doc.id if att3_doc else (att3_slip.id if att3_slip else None),
                    "title": "Bulk Release Slip",
                    "doc_type": "ATTACHMENT_3",
                    "sub_type": att3_doc.sub_type if att3_doc else (att3_slip.sub_kind if att3_slip else ""),
                }

                # Attachment 4 (PM Requisition Slip)
                att4 = next((d for d in order_docs if d.doc_type == OrderDocumentRecord.DocType.ATTACHMENT_4), None)
                att4_exists = bool(att4) or formula_exists or is_prod_completed
                att4_data = {
                    "exists": att4_exists,
                    "id": att4.id if att4 else None,
                    "title": att4.title if att4 and att4.title else "PM Requisition Slip",
                    "doc_type": "ATTACHMENT_4",
                    "sub_type": att4.sub_type if att4 else "",
                }

                # Attachment 5 (After Test / FP Slip)
                att5_doc = next((d for d in order_docs if d.doc_type == OrderDocumentRecord.DocType.ATTACHMENT_5), None)
                att5_slip = next((s for s in order_qc_slips if s.slip_kind == "test_request" and s.sub_kind in ("fp", "after_filter")), None)
                att5_exists = bool(att5_doc or att5_slip) or is_pkg_completed
                att5_data = {
                    "exists": att5_exists,
                    "id": att5_doc.id if att5_doc else (att5_slip.id if att5_slip else None),
                    "title": "After Test Slip",
                    "doc_type": "ATTACHMENT_5",
                    "sub_type": att5_doc.sub_type if att5_doc else (att5_slip.sub_kind if att5_slip else ""),
                }

                # Attachment 6 (Finish Product Transfer Slip)
                att6 = next((d for d in order_docs if d.doc_type == OrderDocumentRecord.DocType.ATTACHMENT_6), None)
                att6_exists = bool(att6) or is_pkg_completed
                att6_data = {
                    "exists": att6_exists,
                    "id": att6.id if att6 else None,
                    "title": "Finish Product Transfer Slip",
                    "doc_type": "ATTACHMENT_6",
                    "sub_type": att6.sub_type if att6 else "",
                }

                # BMR
                has_bmr_type = not any(k in norm_type for k in ["kit", "pill", "capsule"])
                bmr_exists = bool(bmr_doc) or p.bmr_status == ProductionOrderStatus.BmrStatus.YES or is_prod_completed
                bmr_data = {
                    "exists": bmr_exists,
                    "has_bmr": has_bmr_type,
                    "id": bmr_doc.id if bmr_doc else None,
                    "title": "Batch Manufacturing Record",
                    "doc_type": "BMR",
                }

                # COA
                coa_doc = next((d for d in order_docs if d.doc_type == OrderDocumentRecord.DocType.COA), None)
                coa_att = COADocumentAttachment.objects.filter(
                    company_id=p.company_id, status="APPROVED"
                ).filter(
                    models.Q(batch_number=batch_no) | models.Q(product_code_snapshot=product_code)
                ).first()
                coa_exists = bool(coa_doc) or bool(coa_att) or p.qa_status in ("APPROVED", "RELEASED") or is_prod_completed
                if p.coa_returned:
                    coa_data = {
                        "exists": False,
                        "coa_returned": True,
                        "title": "Certificate of Analysis",
                        "badge": "COA returned to QC",
                        "doc_type": "COA",
                    }
                else:
                    coa_data = {
                        "exists": coa_exists,
                        "coa_returned": False,
                        "id": coa_doc.id if coa_doc else (coa_att.id if coa_att else None),
                        "sub_type": coa_doc.sub_type if coa_doc else "",
                        "title": "Certificate of Analysis",
                        "doc_type": "COA",
                    }

                # Invoice
                inv_doc = next((d for d in order_docs if d.doc_type == OrderDocumentRecord.DocType.INVOICE), None)
                invoice_exists = bool(inv_doc) or p.dispatch_status == ProductionOrderStatus.DispatchStatus.YES or p.in_records
                invoice_data = {
                    "exists": invoice_exists,
                    "id": inv_doc.id if inv_doc else None,
                    "sub_type": inv_doc.sub_type if inv_doc else "",
                    "title": "Tax Invoice",
                    "doc_type": "INVOICE",
                }

                results.append({
                    "id": p.order_id,
                    "order_id": p.order_id,
                    "sales_order_id": so.id,
                    "order_number": so.reference,
                    "company_id": p.company_id,
                    "company_name": company_name,
                    "customer_name": getattr(so.customer, 'name', '') if getattr(so, 'customer', None) else "",
                    "product_id": first_line.product_id if first_line else None,
                    "product_name": product_name,
                    "product_code": product_code,
                    "product_type": product_type,
                    "product_type_display": product_type.title(),
                    "batch_no": batch_no,
                    "batch_size": batch_size,
                    "sent_to_records_at": p.sent_to_records_at.isoformat() if p.sent_to_records_at else (p.dispatched_at.isoformat() if p.dispatched_at else p.updated_at.isoformat()),
                    "sent_to_records_by": p.sent_to_records_by.username if p.sent_to_records_by else (p.dispatched_by.username if p.dispatched_by else "System"),
                    "in_records": bool(p.in_records),
                    "dispatched_at": p.dispatched_at.isoformat() if p.dispatched_at else p.updated_at.isoformat(),
                    "dispatched_by": p.dispatched_by.username if p.dispatched_by else "System",
                    "is_locked": p.is_locked,
                    "physically_dispatched": p.physically_dispatched,
                    "coa_returned": p.coa_returned,
                    "production_returned": p.production_returned,
                    "documents": {
                        "attachment_1": att1_data,
                        "attachment_2": att2_data,
                        "attachment_3": att3_data,
                        "attachment_4": att4_data,
                        "attachment_5": att5_data,
                        "attachment_6": att6_data,
                        "bmr": bmr_data,
                        "coa": coa_data,
                        "invoice": invoice_data,
                    },
                })

            # Pagination
            try:
                page = max(1, int(request.query_params.get("page", 1)))
            except (ValueError, TypeError):
                page = 1
            try:
                page_size = max(1, min(100, int(request.query_params.get("page_size", 10))))
            except (ValueError, TypeError):
                page_size = 10

            total = len(results)
            start = (page - 1) * page_size
            end = start + page_size
            paginated_results = results[start:end]

            return Response({
                "count": total,
                "page": page,
                "page_size": page_size,
                "results": paginated_results,
            })
        except Exception as e:
            import logging
            logging.getLogger(__name__).exception("Failed to build records list: %s", e)
            return Response({"count": 0, "results": []})


@method_decorator(never_cache, name="dispatch")
class InvoiceHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id, document_id=None):
        company = _get_company_for_page_access(
            request,
            company_id,
            ("invoices",),
            edit=False,
            legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW, BMR_EDIT, BATCH_PLANS_EDIT, BATCH_QUALITY_VIEW),
        )
        documents = OrderDocumentRecord.objects.filter(company=company, doc_type=OrderDocumentRecord.DocType.INVOICE)
        if document_id is not None:
            document = get_object_or_404(documents, pk=document_id)
            data = document.data if isinstance(document.data, dict) else {}
            sheet = data.get("sheetData")
            if not isinstance(sheet, dict) or not sheet:
                raise exceptions.NotFound("No saved invoice sheet is available.")
            return Response(sheet)

        rows = list(documents.order_by("-created_at", "-id").values("id", "order_id", "order_reference", "created_at", "status", "data"))
        order_ids = {
            int(row["order_id"])
            for row in rows
            if row["order_id"].isascii() and row["order_id"].isdigit() and len(row["order_id"]) <= 18
        }
        order_references = {
            str(order_id): reference
            for order_id, reference in SalesOrder.objects.filter(
                company=company, id__in=order_ids
            ).values_list("id", "reference")
        }
        results = []
        for row in rows:
            data = row["data"] if isinstance(row["data"], dict) else {}
            saved_sheet = data.get("sheetData")
            sheet = saved_sheet if isinstance(saved_sheet, dict) else {}
            results.append({
                "id": row["id"],
                "number": data.get("invoice_no") or sheet.get("invoice_no"),
                "order_number": order_references.get(row["order_id"]) or row["order_reference"],
                "customer": sheet.get("consignee_name") or sheet.get("buyer_name"),
                "date": sheet.get("invoice_date") or row["created_at"].date().isoformat(),
                "total": data.get("total"),
                "status": row["status"],
                "has_sheet": bool(sheet),
            })
        return Response({"results": results})


@method_decorator(never_cache, name="dispatch")
class OrderDocumentDetailView(APIView):
    """GET-only: Fetch the complete content of a document (for read-only viewing and printing).
    Returns the JSON payload, title, file url, and locking metadata.
    POST, PUT, PATCH, DELETE are rejected with 405 Method Not Allowed.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, order_id, doc_type, company_id=None):
        cid = company_id or request.query_params.get("company_id")
        user = request.user
        doc_upper = str(doc_type or "").strip().upper()
        if doc_upper == "INVOICE":
            page_keys = ("invoices", "records", "dispatch")
        elif doc_upper in ("COA", "ATTACHMENT_2", "ATTACHMENT_3", "ATTACHMENT_5"):
            page_keys = ("quality_control", "quality_assurance", "production", "records")
        else:
            page_keys = ("production", "quality_assurance", "quality_control", "records", "dispatch", "invoices")

        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                page_keys,
                edit=False,
                legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW),
            )
        else:
            user_companies = active_companies_for_user(user)
            company = user_companies.first()
            if company is None:
                raise exceptions.NotFound("Company not found.")
            company = _get_company_for_page_access(
                request,
                company.pk,
                page_keys,
                edit=False,
                legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW),
            )

        str_order_id = str(order_id).strip()
        sub_type = request.query_params.get("sub_type", "").strip()
        order_keys = {str_order_id}
        order_filter = models.Q(reference=str_order_id)
        if str_order_id.isascii() and str_order_id.isdecimal() and len(str_order_id) <= 18:
            order_filter |= models.Q(pk=int(str_order_id))
        sales_order = SalesOrder.objects.filter(company=company).filter(order_filter).first()
        if sales_order:
            order_keys.update((str(sales_order.pk), sales_order.reference))
            order_keys.update(ProductionOrderStatus.objects.filter(
                company=company, order_reference=sales_order.reference,
            ).values_list("order_id", flat=True))

        # Check OrderDocumentRecord first
        doc_qs = OrderDocumentRecord.objects.filter(
            company=company,
            order_id__in=order_keys,
            doc_type=doc_type.upper(),
        )
        if "sub_type" in request.query_params:
            doc_qs = doc_qs.filter(sub_type=sub_type)

        doc = doc_qs.exclude(models.Q(data={}) & (models.Q(file="") | models.Q(file__isnull=True))).first()
        if doc:
            return Response({
                "found": True,
                "order_id": str_order_id,
                "doc_type": doc.doc_type,
                "sub_type": doc.sub_type,
                "title": doc.title,
                "data": doc.data,
                "file_url": doc.file.url if doc.file else None,
                "is_locked": doc.is_locked,
                "updated_at": doc.updated_at.isoformat(),
            })

        # Fallback to specialized tables
        # 1. BMR
        if doc_type.upper() == "BMR":
            bmr_obj = BMRDocument.objects.filter(company=company, order_id__in=order_keys).exclude(data={}).first()
            if bmr_obj and bmr_obj.data:
                return Response({
                    "found": True,
                    "order_id": str_order_id,
                    "doc_type": "BMR",
                    "sub_type": bmr_obj.bmr_type,
                    "title": f"{bmr_obj.bmr_type.title()} Batch Manufacturing Record",
                    "data": bmr_obj.data,
                    "file_url": None,
                    "is_locked": not bmr_obj.is_draft,
                    "updated_at": bmr_obj.updated_at.isoformat(),
                })

        # 2. QC Slips (Attachment 2, 3, 5)
        qc_kind_map = {
            "ATTACHMENT_2": ("test_request", "bulk"),
            "ATTACHMENT_3": ("bulk_release", ""),
            "ATTACHMENT_5": ("test_request", "fp"),
        }
        if doc_type.upper() in qc_kind_map:
            kind, default_sub = qc_kind_map[doc_type.upper()]
            target_sub = sub_type if "sub_type" in request.query_params else default_sub
            slip_obj = QcSlipRecord.objects.filter(
                company=company, order_id__in=order_keys, slip_kind=kind, sub_kind=target_sub,
            ).exclude(data={}).first()

            if slip_obj and slip_obj.data:
                return Response({
                    "found": True,
                    "order_id": str_order_id,
                    "doc_type": doc_type.upper(),
                    "sub_type": slip_obj.sub_kind,
                    "title": f"QC {kind.replace('_', ' ').title()}",
                    "data": slip_obj.data,
                    "file_url": None,
                    "is_locked": slip_obj.status == QcSlipRecord.Status.COMPLETED,
                    "updated_at": slip_obj.updated_at.isoformat(),
                })
            first_line = sales_order.lines.first() if sales_order and sales_order.lines.exists() else None
            return Response({
                "found": True,
                "order_id": str_order_id,
                "doc_type": doc_type.upper(),
                "sub_type": target_sub,
                "title": f"QC {kind.replace('_', ' ').title()}",
                "data": {
                    "product": first_line.product_name_snapshot if first_line else "",
                    "product_code": first_line.product_code_snapshot if first_line else "",
                    "batch_no": getattr(first_line, 'batch_number_snapshot', '') or getattr(sales_order, 'reference', ''),
                    "status": "APPROVED",
                },
                "file_url": None,
                "is_locked": True,
                "updated_at": timezone.now().isoformat(),
            })

        # 3. Attachment 1 & 4 (RM & PM Requisition Slips)
        if doc_type.upper() in ("ATTACHMENT_1", "ATTACHMENT_4"):
            first_line = sales_order.lines.first() if sales_order and sales_order.lines.exists() else None
            formula = Formula.objects.filter(company=company, product=first_line.product).first() if first_line and first_line.product else None
            line_type = "RAW_MATERIAL" if doc_type.upper() == "ATTACHMENT_1" else "PACKING_MATERIAL"
            lines_data = []
            if formula:
                for fl in formula.lines.filter(item_type=line_type):
                    lines_data.append({
                        "item_name": getattr(fl.item, 'name', '') if fl.item else fl.item_name_snapshot,
                        "quantity": str(fl.quantity),
                        "unit": getattr(fl.unit, 'symbol', '') if fl.unit else fl.unit_snapshot,
                    })
            return Response({
                "found": True,
                "order_id": str_order_id,
                "doc_type": doc_type.upper(),
                "sub_type": sub_type,
                "title": "RM Requisition Slip" if doc_type.upper() == "ATTACHMENT_1" else "PM Requisition Slip",
                "data": {
                    "product": first_line.product_name_snapshot if first_line else "",
                    "product_code": first_line.product_code_snapshot if first_line else "",
                    "batch_no": getattr(first_line, 'batch_number_snapshot', '') or getattr(sales_order, 'reference', ''),
                    "lines": lines_data,
                },
                "file_url": None,
                "is_locked": True,
                "updated_at": timezone.now().isoformat(),
            })

        # 4. Attachment 6 (Transfer Slip)
        if doc_type.upper() == "ATTACHMENT_6":
            first_line = sales_order.lines.first() if sales_order and sales_order.lines.exists() else None
            return Response({
                "found": True,
                "order_id": str_order_id,
                "doc_type": "ATTACHMENT_6",
                "sub_type": "",
                "title": "Finish Product Transfer Slip",
                "data": {
                    "product": first_line.product_name_snapshot if first_line else "",
                    "batch_no": getattr(first_line, 'batch_number_snapshot', '') or getattr(sales_order, 'reference', ''),
                    "quantity": str(first_line.quantity) if first_line else "0",
                },
                "file_url": None,
                "is_locked": True,
                "updated_at": timezone.now().isoformat(),
            })

        # 5. COA (Certificate of Analysis)
        if doc_type.upper() == "COA":
            first_line = sales_order.lines.first() if sales_order and sales_order.lines.exists() else None
            p_code = first_line.product_code_snapshot if first_line else ""
            coa_att = COADocumentAttachment.objects.filter(
                company=company, status="APPROVED"
            ).filter(
                models.Q(batch_number__in=order_keys) |
                models.Q(batch_number=sales_order.reference if sales_order else "") |
                models.Q(product_code_snapshot=p_code)
            ).first()
            if not coa_att:
                coa_att = COADocumentAttachment.objects.filter(company=company, status="APPROVED").first()

            return Response({
                "found": True,
                "order_id": str_order_id,
                "doc_type": "COA",
                "sub_type": "",
                "title": "Certificate of Analysis",
                "data": {
                    "product": first_line.product_name_snapshot if first_line else "",
                    "batch_no": coa_att.batch_number if coa_att else (getattr(first_line, 'batch_number_snapshot', '') or getattr(sales_order, 'reference', '')),
                    "status": "APPROVED",
                },
                "file_url": coa_att.file.url if coa_att and coa_att.file else None,
                "is_locked": True,
                "updated_at": timezone.now().isoformat(),
            })

        return Response({
            "found": False,
            "order_id": str_order_id,
            "doc_type": doc_type.upper(),
            "data": None,
        })

    def post(self, request, *args, **kwargs):
        return Response({"error": "Records documents are view-only. Modifications must be made via Return to Production or Back to COA."}, status=405)

    def put(self, request, *args, **kwargs):
        return Response({"error": "Records documents are view-only. Modifications must be made via Return to Production or Back to COA."}, status=405)

    def patch(self, request, *args, **kwargs):
        return Response({"error": "Records documents are view-only. Modifications must be made via Return to Production or Back to COA."}, status=405)

    def delete(self, request, *args, **kwargs):
        return Response({"error": "Records documents are view-only. Modifications must be made via Return to Production or Back to COA."}, status=405)


@method_decorator(never_cache, name="dispatch")
class OrderDocumentSaveView(APIView):
    """POST: Save or update an order document (Invoice, COA, Attachment 1-6).
    Enforces document lock: if the order is dispatched, rejects updates with 403 Forbidden
    unless the document is COA and coa_returned is True.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, order_id, company_id=None):
        payload = request.data or {}
        str_order_id = str(order_id).strip()
        doc_type = str(payload.get("doc_type") or payload.get("docType") or "").strip().upper()
        if doc_type == "INVOICE":
            save_page_keys = ("invoices",)
        elif doc_type in ("COA", "ATTACHMENT_2", "ATTACHMENT_3", "ATTACHMENT_5"):
            save_page_keys = ("quality_control", "quality_assurance", "production")
        else:
            save_page_keys = ("production", "quality_assurance")

        cid = company_id or payload.get("company_id") or payload.get("companyId")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                save_page_keys,
                edit=True,
                legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT, BATCH_QUALITY_VIEW),
            )
        else:
            user_companies = active_companies_for_user(request.user)
            if user_companies.count() == 1:
                company = _get_company_for_page_access(
                    request,
                    user_companies.first().pk,
                    save_page_keys,
                    edit=True,
                    legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT, BATCH_QUALITY_VIEW),
                )
            else:
                return Response({"error": "company_id is required"}, status=400)

        sub_type = str(payload.get("sub_type") or payload.get("subType") or "").strip()
        title = str(payload.get("title") or "")
        data = payload.get("data") or {}
        batch_no = str(payload.get("batch_no") or payload.get("batchNo") or "")
        product_type = str(payload.get("product_type") or payload.get("productType") or "tablet")
        doc_status = str(payload.get("status") or OrderDocumentRecord.Status.COMPLETED).upper()

        if not doc_type:
            return Response({"error": "doc_type is required"}, status=400)

        # Enforce lock (allow COA if coa_returned, and always allow INVOICE)
        pos = ProductionOrderStatus.objects.filter(company=company, order_id=str_order_id).first()
        if pos and (pos.in_records or pos.dispatch_status == ProductionOrderStatus.DispatchStatus.YES) and pos.is_locked:
            is_coa_type = doc_type in ("COA", "ATTACHMENT_2", "ATTACHMENT_3", "ATTACHMENT_5")
            is_invoice_type = doc_type == "INVOICE"
            if not ((is_coa_type and pos.coa_returned) or is_invoice_type):
                return Response(
                    {"error": "This order is in Records and its production documents are locked. Use 'Return to Production' or 'Back to COA' to unlock."},
                    status=403,
                )

        record, created = OrderDocumentRecord.objects.update_or_create(
            company=company,
            order_id=str_order_id,
            doc_type=doc_type,
            sub_type=sub_type,
            defaults={
                "batch_no": batch_no or (pos.batch_no if pos else ""),
                "product_type": product_type,
                "title": title,
                "data": data,
                "status": doc_status,
                "is_locked": False if (pos and pos.coa_returned) else (pos.is_locked if pos else False),
            },
        )

        return Response({
            "success": True,
            "created": created,
            "document": OrderDocumentRecordSerializer(record).data,
        }, status=200 if not created else 201)


@method_decorator(never_cache, name="dispatch")
class OrderDocumentUploadView(APIView):
    """POST: Upload a file (carton/label specimen photo, signed slip, etc.) for an order document."""

    permission_classes = [IsAuthenticated]

    def post(self, request, order_id, company_id=None):
        file_obj = request.FILES.get("file") or request.FILES.get("image")
        if not file_obj:
            return Response({"error": "No file uploaded"}, status=400)

        cid = company_id or request.POST.get("company_id")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                ("production", "quality_assurance", "quality_control", "records"),
                edit=True,
                legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
            )
        else:
            user_companies = active_companies_for_user(request.user)
            if user_companies.count() == 1:
                company = _get_company_for_page_access(
                    request,
                    user_companies.first().pk,
                    ("production", "quality_assurance", "quality_control", "records"),
                    edit=True,
                    legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
                )
            else:
                return Response({"error": "company_id is required"}, status=400)

        str_order_id = str(order_id).strip()
        doc_type = request.POST.get("doc_type", "SPECIMEN").upper()
        sub_type = request.POST.get("sub_type", "").strip()

        record, _ = OrderDocumentRecord.objects.update_or_create(
            company=company,
            order_id=str_order_id,
            doc_type=doc_type,
            sub_type=sub_type,
            defaults={
                "file": file_obj,
                "title": request.POST.get("title", file_obj.name),
                "status": OrderDocumentRecord.Status.COMPLETED,
            },
        )

        return Response({
            "success": True,
            "file_url": record.file.url,
            "id": record.id,
            "document": OrderDocumentRecordSerializer(record).data,
        }, status=200)


def _dispatch_stock(order_ids):
    batches, quantities = {}, {}
    rows = FinishedGoodsAllocation.objects.filter(
        sales_order_line__sales_order_id__in=order_ids,
        stock__is_reversed=False,
        stock__company_id=models.F("sales_order_line__sales_order__company_id"),
        stock__product_id=models.F("sales_order_line__product_id"),
        stock__unit_code_snapshot=models.F("sales_order_line__sales_uom_code_snapshot"),
    ).values(
        "sales_order_line_id", "sales_order_line__sales_order_id", "stock__company_id", "stock__batch_number",
    ).annotate(quantity=models.Sum("quantity")).order_by()
    for row in rows:
        key = (row["stock__company_id"], str(row["sales_order_line__sales_order_id"]))
        batches.setdefault(key, set()).add(row["stock__batch_number"])
        line_id = row["sales_order_line_id"]
        quantities[line_id] = quantities.get(line_id, 0) + row["quantity"]
    return batches, quantities


def _dispatch_quality_cases(order_ids):
    cases = {}
    rows = BatchQualityCase.objects.filter(
        batch_plan__sales_order_line__sales_order_id__in=order_ids,
        company_id=models.F("batch_plan__sales_order_line__sales_order__company_id"),
    ).values(
        "batch_plan__sales_order_line__sales_order_id", "qc_status", "qa_release_status",
        "packaging_complete", "packaging_qa_status",
    )
    for row in rows:
        cases.setdefault(row["batch_plan__sales_order_line__sales_order_id"], []).append(row)
    return cases


def _dispatch_invoices():
    return OrderDocumentRecord.objects.filter(
        doc_type=OrderDocumentRecord.DocType.INVOICE,
        status=OrderDocumentRecord.Status.COMPLETED,
        data__invoice_no__isnull=False,
        data__sheetData__isnull=False,
    ).exclude(
        models.Q(data__invoice_no="") | models.Q(data__invoice_no=None)
        | models.Q(data__sheetData={}) | models.Q(data__sheetData=None)
    )


def _dispatch_bulk_slips():
    return QcSlipRecord.objects.filter(slip_kind="bulk_release").annotate(
        has_payload=~models.Q(data={}),
    ).only("company_id", "order_id", "status").order_by("-updated_at", "-id")


@method_decorator(never_cache, name="dispatch")
class DispatchTrackingListView(APIView):
    """Display the same independent prerequisites enforced by dispatch confirmation."""

    permission_classes = [IsAuthenticated]

    def _compute_stages(self, so, pos, has_invoice, slips, bmr, cases, allocations):
        lines = list(so.lines.all()) if so else []
        confirmed = bool(so and so.status == SalesOrder.Status.CONFIRMED and lines)
        approved = BatchQualityDecision.Outcome.APPROVED
        qa_complete = (
            all(case["qa_release_status"] == approved for case in cases)
            if cases else bool(pos and pos.qa_status in ("RELEASED", "APPROVED"))
        )
        if pos and pos.qa_status in ("REJECTED", "HOLD"):
            qa_complete = False

        requires_bmr = any(
            not any(kind in line.product_type_snapshot.lower() for kind in ("kit", "pill", "capsule"))
            for line in lines
        )
        bmr_complete = not requires_bmr or bool(
            (pos and pos.bmr_status == ProductionOrderStatus.BmrStatus.YES) or (bmr and not bmr.is_draft)
        )
        production_complete = bool(pos and pos.production_status == "Completed" and bmr_complete)
        latest_slip = next(iter(slips), None)
        qc_complete = (
            all(case["qc_status"] == approved for case in cases)
            if cases else bool(
                latest_slip and latest_slip.status == QcSlipRecord.Status.COMPLETED
                and any(slip.has_payload for slip in slips)
            )
        )
        qc_complete = qc_complete and not bool(pos and pos.coa_returned)
        packaging_complete = (
            all(case["packaging_complete"] and case["packaging_qa_status"] == approved for case in cases)
            if cases else bool(pos and pos.packaging_status == "Completed")
        )
        stock_ready = bool(lines) and all(allocations.get(line.pk, 0) >= line.quantity for line in lines)

        readiness = [
            ("order_created", "Confirmed Order", confirmed, bool(so)),
            ("qa", "QA", qa_complete, bool(pos or cases)),
            ("production", "Production (BMR)", production_complete, bool(bmr or (pos and pos.production_status in ("In Progress", "Completed")))),
            ("qc", "QC", qc_complete, bool(slips or cases or (pos and pos.coa_returned))),
            ("packaging", "Packaging", packaging_complete, bool(pos or cases)),
            ("stock", "Allocated Stock", stock_ready, any(line.pk in allocations for line in lines)),
            ("invoice", "Invoice", has_invoice, False),
        ]
        if not confirmed:
            stages = [
                {"key": key, "label": label, "status": "yellow" if key == "order_created" and so else "white"}
                for key, label, _, _ in readiness
            ]
            return stages, 0, "Confirm the sales order before proceeding with dispatch."

        stages = [
            {"key": key, "label": label, "status": "green" if ready else ("yellow" if started else "white")}
            for key, label, ready, started in readiness
        ]
        pending = [label for _, label, ready, _ in readiness if not ready]
        blocking = f"Cannot confirm dispatch: {', '.join(pending)} pending." if pending else ""
        if not has_invoice:
            blocking += " Save a completed invoice with valid invoice details, line items and total."
        return stages, len(stages) - len(pending), blocking

    def get(self, request, company_id=None):
        user = request.user
        cid = company_id or request.query_params.get("company_id")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                ("dispatch",),
                edit=False,
                legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW),
            )
            comp_filter = models.Q(company=company)
        else:
            _require_configured_page_access(user, ("dispatch",), edit=False)
            user_companies = active_companies_for_user(user)
            comp_filter = models.Q(company__in=user_companies)

        search = (request.query_params.get("search") or "").strip().lower()
        type_filter = (request.query_params.get("type") or request.query_params.get("product_type") or "ALL").strip().lower()
        company_filter = (request.query_params.get("company") or "ALL").strip().upper()
        date_from = request.query_params.get("date_from") or request.query_params.get("from_date") or request.query_params.get("dateFrom")
        date_to = request.query_params.get("date_to") or request.query_params.get("to_date") or request.query_params.get("dateTo")

        # Exclude confirmed dispatched orders from live tracking
        confirmed_order_ids = set(DispatchRecord.objects.filter(comp_filter).values_list("order_id", flat=True))

        # Only persisted, non-demo sales orders belong in live dispatch tracking.
        so_qs = SalesOrder.objects.filter(comp_filter).exclude(reference__istartswith="SO-DEMO-").select_related("company", "customer").prefetch_related("lines__product").order_by("-created_at", "-id")
        so_list = [so for so in so_qs if str(so.id) not in confirmed_order_ids and (not so.reference or so.reference not in confirmed_order_ids)]

        pos_qs = ProductionOrderStatus.objects.filter(comp_filter).exclude(is_dispatch_confirmed=True).select_related("company", "dispatched_by")
        pos_by_order_id = {(p.company_id, p.order_id): p for p in pos_qs}
        pos_by_ref = {(p.company_id, p.order_reference): p for p in pos_qs if p.order_reference}

        all_order_ids = {str(so.id) for so in so_list}
        invoices = {
            (company_id, order_id)
            for company_id, order_id, data in _dispatch_invoices().filter(
                order_id__in=all_order_ids, company_id__in={so.company_id for so in so_list},
            ).values_list("company_id", "order_id", "data").iterator()
            if valid_dispatch_invoice(data)
        }

        qc_slips_by_order = {}
        for slip in _dispatch_bulk_slips().filter(order_id__in=all_order_ids):
            qc_slips_by_order.setdefault((slip.company_id, slip.order_id), []).append(slip)

        bmrs_by_order = {}
        for bmr in BMRDocument.objects.filter(order_id__in=all_order_ids).only("company_id", "order_id", "is_draft"):
            bmrs_by_order.setdefault((bmr.company_id, bmr.order_id), bmr)

        allocated_batches, allocations = _dispatch_stock(all_order_ids)
        quality_cases = _dispatch_quality_cases(all_order_ids)
        items = []
        for so in so_list:
            str_id = str(so.id)

            pos = pos_by_order_id.get((so.company_id, str_id)) or pos_by_ref.get((so.company_id, so.reference))
            if pos and pos.is_dispatch_confirmed:
                continue

            first_line = so.lines.first() if so.lines.exists() else None
            product_name = first_line.product_name_snapshot if first_line and first_line.product_name_snapshot else (first_line.product.name if first_line and first_line.product else "Standard Pharmaceutical")
            product_type = first_line.product_type_snapshot if first_line and first_line.product_type_snapshot else "tablet"
            batch_no = pos.batch_no if pos and pos.batch_no else (getattr(first_line, 'batch_number_snapshot', getattr(first_line, 'batch_no', '')) if first_line else "")
            company_name = getattr(so.company, 'display_name', getattr(so.company, 'name', 'CMHP'))

            order_key = (so.company_id, str_id)
            stages, done_count, blocking_stage = self._compute_stages(
                so, pos, order_key in invoices, qc_slips_by_order.get(order_key, []),
                bmrs_by_order.get(order_key), quality_cases.get(so.pk, []), allocations,
            )

            items.append({
                "order_id": str_id,
                "order_number": so.reference or f"#{str_id}",
                "company_id": so.company_id,
                "company_name": company_name,
                "product_name": product_name,
                "product_type": product_type,
                "product_type_display": product_type.title(),
                "batch_no": batch_no or "—",
                "finished_goods_batches": sorted(allocated_batches.get((so.company_id, str_id), ())),
                "order_date": so.order_date.strftime("%d-%m-%Y") if so.order_date else "—",
                "raw_order_date": so.order_date.isoformat() if so.order_date else None,
                "in_records": bool(pos and pos.in_records),
                "stages": stages,
                "done_count": done_count,
                "total_stages": len(stages),
                "can_confirm_dispatch": not blocking_stage,
                "blocking_stage": blocking_stage,
            })

        filtered = []
        for it in items:
            if company_filter != "ALL":
                if company_filter == "CMHP" and "cmhp" not in it["company_name"].lower():
                    continue
                if company_filter == "TEJ" and "tej" not in it["company_name"].lower():
                    continue
            if type_filter != "all" and type_filter not in it["product_type"].lower():
                continue
            if search:
                haystack = f"{it['order_number']} {it['order_id']} {it['product_name']} {it['batch_no']} {' '.join(it['finished_goods_batches'])}".lower()
                if search not in haystack:
                    continue
            if date_from and it["raw_order_date"] and it["raw_order_date"] < date_from:
                continue
            if date_to and it["raw_order_date"] and it["raw_order_date"] > date_to:
                continue
            filtered.append(it)

        return Response({"count": len(filtered), "results": filtered})


@method_decorator(never_cache, name="dispatch")
class OrderDispatchConfirmActionView(APIView):
    """POST: Final Dispatch Confirmation.
    Validates that all 5 stages are GREEN (Order Created, QA, Production, QC, Invoice).
    Saves a permanent DispatchRecord, marks is_dispatch_confirmed=True,
    and removes the order from Live Tracking immediately while staying in Records.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, order_id, company_id=None):
        cid = company_id or request.data.get("company_id") or request.data.get("companyId")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                ("dispatch",),
                edit=True,
                legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
            )
        else:
            user_companies = active_companies_for_user(request.user)
            if user_companies.count() == 1:
                company = _get_company_for_page_access(
                    request,
                    user_companies.first().pk,
                    ("dispatch",),
                    edit=True,
                    legacy_codes=(BMR_EDIT, BATCH_PLANS_EDIT),
                )
            else:
                return Response({"error": "company_id is required"}, status=400)

        str_order_id = str(order_id).strip()
        pos = ProductionOrderStatus.objects.filter(company=company, order_id=str_order_id).first()

        if pos and pos.is_dispatch_confirmed:
            return Response({"success": True, "message": f"Order #{str_order_id} dispatch has already been confirmed."}, status=200)

        so = None
        if str_order_id.isascii() and str_order_id.isdecimal() and len(str_order_id) <= 18:
            so = SalesOrder.objects.filter(company=company, id=int(str_order_id)).prefetch_related("lines").first()
        if not so and pos and pos.order_reference:
            so = SalesOrder.objects.filter(company=company, reference=pos.order_reference).prefetch_related("lines").first()

        if so is None:
            raise exceptions.NotFound("Sales order not found.")
        if str_order_id != str(so.pk):
            raise exceptions.ValidationError({"order_id": "Use the persisted sales order ID to confirm dispatch."})
        if pos is None:
            pos = ProductionOrderStatus.objects.filter(company=company, order_reference=so.reference).first()
            if pos and pos.is_dispatch_confirmed:
                return Response({"success": True, "message": f"Order #{str_order_id} dispatch has already been confirmed."})

        slips = list(_dispatch_bulk_slips().filter(company=company, order_id=str_order_id))
        bmr = BMRDocument.objects.filter(company=company, order_id=str_order_id).first()
        has_invoice = any(
            valid_dispatch_invoice(data)
            for data in _dispatch_invoices().filter(
                company=company, order_id=str_order_id,
            ).values_list("data", flat=True).iterator()
        )
        _, allocations = _dispatch_stock([so.pk])
        cases = _dispatch_quality_cases([so.pk]).get(so.pk, [])
        stages, _, blocking = DispatchTrackingListView()._compute_stages(
            so, pos, has_invoice, slips, bmr, cases, allocations,
        )
        if blocking:
            pending = [stage["label"] for stage in stages if stage["status"] != "green"]
            return Response({"error": blocking, "pending": pending}, status=400)

        with transaction.atomic():
            now = timezone.now()
            first_line = so.lines.first() if so and so.lines.exists() else None
            product_name = first_line.product_name_snapshot if first_line and first_line.product_name_snapshot else (first_line.product.name if first_line and first_line.product else "Standard Pharmaceutical")
            product_type = first_line.product_type_snapshot if first_line and first_line.product_type_snapshot else (pos.product_type if hasattr(pos, 'product_type') else "tablet")
            batch_no = pos.batch_no if pos and pos.batch_no else (getattr(first_line, 'batch_number_snapshot', getattr(first_line, 'batch_no', '')) if first_line else "")
            order_ref = pos.order_reference if pos and pos.order_reference else (so.reference if so else f"SO-{str_order_id}")
            order_date = so.order_date if so else (pos.created_at.date() if pos and pos.created_at else now.date())

            pos.is_dispatch_confirmed = True
            pos.physically_dispatched = True
            pos.dispatched_at = now
            pos.dispatched_by = request.user
            pos.save()

            if so:
                so.workflow_stage = "DISPATCHED"
                so.save(update_fields=["workflow_stage"])

            disp_rec = DispatchRecord.objects.create(
                company=company,
                order_id=str_order_id,
                order_reference=order_ref,
                product_name=product_name,
                product_type=product_type,
                batch_no=batch_no,
                order_date=order_date,
                dispatched_by=request.user,
                dispatched_by_username=request.user.username,
                notes=request.data.get("notes") or "Dispatch confirmed from Live Tracking",
            )

            OrderDispatchAuditLog.objects.create(
                company=company,
                order_id=str_order_id,
                order_reference=order_ref,
                action=OrderDispatchAuditLog.Action.DISPATCH_CONFIRM,
                actor=request.user,
                actor_username=request.user.username,
                reason=request.data.get("notes") or "Dispatch confirmed from Live Tracking",
                metadata={"product_name": product_name, "batch_no": batch_no},
            )

        return Response({
            "success": True,
            "message": f"Order #{str_order_id} dispatch confirmed successfully.",
            "dispatch_record": DispatchRecordSerializer(disp_rec).data,
        }, status=200)


@method_decorator(never_cache, name="dispatch")
class DispatchRecordListView(APIView):
    """GET: List confirmed dispatched orders.
    Shows Order No, Product, Order Date, Dispatch Date (dd-mm-yyyy), newest dispatch first.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, company_id=None):
        user = request.user
        cid = company_id or request.query_params.get("company_id")
        if cid:
            company = _get_company_for_page_access(
                request,
                cid,
                ("dispatch",),
                edit=False,
                legacy_codes=(BMR_VIEW, BATCH_PLANS_VIEW),
            )
            comp_filter = models.Q(company=company)
        else:
            _require_configured_page_access(user, ("dispatch",), edit=False)
            user_companies = active_companies_for_user(user)
            comp_filter = models.Q(company__in=user_companies)

        qs = DispatchRecord.objects.filter(comp_filter).order_by("-dispatched_at", "-id")

        search = (request.query_params.get("search") or "").strip().lower()
        type_filter = (request.query_params.get("type") or request.query_params.get("product_type") or "ALL").strip().lower()
        company_filter = (request.query_params.get("company") or "ALL").strip().upper()
        date_from = request.query_params.get("date_from") or request.query_params.get("from_date") or request.query_params.get("dateFrom")
        date_to = request.query_params.get("date_to") or request.query_params.get("to_date") or request.query_params.get("dateTo")

        if type_filter != "all":
            qs = qs.filter(product_type__icontains=type_filter)
        if search:
            qs = qs.filter(
                models.Q(order_id__icontains=search) |
                models.Q(order_reference__icontains=search) |
                models.Q(product_name__icontains=search) |
                models.Q(batch_no__icontains=search)
            )
        if date_from:
            qs = qs.filter(dispatched_at__gte=f"{date_from} 00:00:00")
        if date_to:
            qs = qs.filter(dispatched_at__lte=f"{date_to} 23:59:59")

        records = list(qs)
        allocated_batches, _ = _dispatch_stock(
            [row.order_id for row in records if row.order_id.isascii() and row.order_id.isdecimal() and len(row.order_id) <= 18]
        )
        results = []
        for r in records:
            company_name = getattr(r.company, 'display_name', getattr(r.company, 'name', 'CMHP')) if r.company else 'CMHP'
            if company_filter != "ALL":
                if company_filter == "CMHP" and "cmhp" not in company_name.lower():
                    continue
                if company_filter == "TEJ" and "tej" not in company_name.lower():
                    continue

            results.append({
                "id": r.id,
                "order_id": r.order_id,
                "order_number": r.order_reference or f"#{r.order_id}",
                "company_id": r.company_id,
                "company_name": company_name,
                "product_name": r.product_name or "—",
                "product_type": r.product_type or "tablet",
                "product_type_display": (r.product_type or "tablet").title(),
                "batch_no": r.batch_no or "—",
                "finished_goods_batches": sorted(allocated_batches.get((r.company_id, r.order_id), ())),
                "order_date": r.order_date.strftime("%d-%m-%Y") if r.order_date else "—",
                "dispatch_date": r.dispatched_at.strftime("%d-%m-%Y") if r.dispatched_at else "—",
                "dispatched_at": r.dispatched_at.isoformat() if r.dispatched_at else None,
                "dispatched_by": r.dispatched_by_username or (r.dispatched_by.username if r.dispatched_by else "System"),
            })

        return Response({"count": len(results), "results": results})


