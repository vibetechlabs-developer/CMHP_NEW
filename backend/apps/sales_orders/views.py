import datetime

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import CharField, Count, Exists, OuterRef, Prefetch, Q, Sum, Value
from django.db.models.functions import Cast, Coalesce, NullIf
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework import exceptions, generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.bmr.models import ProductionOrderStatus
from apps.batch_plans.models import BatchNumberAllocation
from apps.batch_plans.numbering import format_batch_number
from apps.common.errors import translate_django_validation_error
from apps.common.pagination import BoundedPageNumberPagination
from apps.common.validation import parse_int_filter
from apps.companies.services import active_companies_for_user
from apps.permissions.services import user_has_permission
from apps.sales_orders.models import WORKFLOW_STAGES, SalesOrder, SalesOrderLine
from apps.sales_orders.serializers import (
    ConfirmationPolicyUpdateSerializer,
    SalesOrderConfirmSerializer,
    SalesOrderCreateSerializer,
    SalesOrderListSerializer,
    SalesOrderSerializer,
    SalesOrderUpdateSerializer,
)
from apps.common.permissions import IsActiveSuperuser
from apps.companies.models import Company
from apps.sales_orders.confirmation import business_today, policy_status
from apps.sales_orders.models import SalesOrderConfirmationPolicy
from apps.sales_orders.preview import build_confirmation_preview
from apps.sales_orders.services import (
    SALES_ORDERS_CONFIRM,
    SALES_ORDERS_DELETE,
    confirm_sales_order,
    create_sales_order,
    delete_sales_order,
    set_workflow_stage,
    update_confirmation_policy,
    update_sales_order,
)

SALES_ORDERS_VIEW = "sales_orders.view"
SALES_ORDERS_CREATE = "sales_orders.create"
SALES_ORDERS_EDIT = "sales_orders.edit"


def official_order_batch_numbers(company, order_ids):
    numbers = {}
    for order_id, number in BatchNumberAllocation.objects.filter(
        batch_plan__company=company,
        batch_plan__sales_order_line__sales_order_id__in=order_ids,
    ).order_by("number", "id").values_list("batch_plan__sales_order_line__sales_order_id", "number"):
        if number:
            numbers.setdefault(order_id, []).append(number)
    return numbers


def order_batch_numbers(company, order_ids, *, official_numbers=None):
    """Return official allocations or a preview ranked by customer and order year."""
    wanted = {oid for oid in order_ids if oid}
    if not wanted:
        return {}

    if official_numbers is None:
        official_numbers = official_order_batch_numbers(company, wanted)
    allocations = {order_id: numbers[0] for order_id, numbers in official_numbers.items()}

    order_groups = list(
        SalesOrder.objects.filter(company=company, pk__in=wanted)
        .values_list("customer_id", "order_date__year")
    )
    siblings = (
        SalesOrder.objects.filter(
            company=company,
            customer_id__in={customer_id for customer_id, _ in order_groups},
            order_date__year__in={year for _, year in order_groups},
        )
        .order_by("order_date", "created_at", "id")
        .values_list("id", "customer_id", "order_date__year", "customer__code")
    )
    sequences = {}
    numbers = dict(allocations)
    for order_id, customer_id, year, code in siblings:
        group = (customer_id, year)
        sequence = sequences[group] = sequences.get(group, 0) + 1
        if order_id in wanted and order_id not in numbers:
            numbers[order_id] = format_batch_number(code or company.code, year, sequence)

    return numbers


def _serialize_order(company, order):
    numbers = order_batch_numbers(company, [order.id])
    return SalesOrderSerializer(order, context={"batch_numbers": numbers}).data


def order_section_flags(order_ids):
    """Which order sections already have saved details.

    Admin is the order itself. Manager is a saved batch plan. Store is a
    saved store-preparation row, either on the order line or on a batch plan.
    """
    wanted = {oid for oid in order_ids if oid}
    if not wanted:
        return {}
    from apps.batch_plans.models import BatchPlan
    from apps.store_preparation.models import StorePreparation

    with_batch = set(
        BatchPlan.objects.filter(sales_order_line__sales_order_id__in=wanted).values_list(
            "sales_order_line__sales_order_id", flat=True
        )
    )
    with_store = set(
        StorePreparation.objects.filter(sales_order_line__sales_order_id__in=wanted).values_list(
            "sales_order_line__sales_order_id", flat=True
        )
    )
    with_store.update(
        StorePreparation.objects.filter(batch_plan__sales_order_line__sales_order_id__in=wanted).values_list(
            "batch_plan__sales_order_line__sales_order_id", flat=True
        )
    )
    return {
        oid: {"has_batch_plan": oid in with_batch, "has_store_prep": oid in with_store}
        for oid in wanted
    }


def _get_company_for_action(request, company_id, *required_permissions):
    """Same helper body every company-scoped app defines locally (see
    apps.customers.views): nonexistent/inactive company or no active
    membership -> one indistinguishable 404; membership present but a
    permission missing -> 403 naming it. No superuser/staff bypass.
    """
    user = request.user
    company = active_companies_for_user(user).filter(pk=company_id).first()
    if company is None:
        raise exceptions.NotFound("Company not found.")
    missing = [code for code in required_permissions if not user_has_permission(user, company, code)]
    if missing:
        raise exceptions.PermissionDenied(f"The following permission(s) are required: {', '.join(missing)}.")
    return company


def _sales_order_queryset():
    return SalesOrder.objects.select_related("company", "customer").prefetch_related(
        Prefetch("lines", queryset=SalesOrderLine.objects.select_related("product__sales_uom").order_by("line_number", "id"))
    )


def _parse_date_filter(raw_value, *, field):
    try:
        return datetime.date.fromisoformat(raw_value.strip())
    except ValueError:
        raise exceptions.ValidationError({field: "Must be a date in YYYY-MM-DD format."})


@method_decorator(never_cache, name="dispatch")
class SalesOrderListCreateView(generics.ListCreateAPIView):
    """GET: `sales_orders.view`. POST: `sales_orders.view` + `sales_orders.create`.

    List filters: `?search=` (order reference, customer name or customer order reference), `?customer=<id>`,
    `?order_date_from=YYYY-MM-DD`, `?order_date_to=YYYY-MM-DD`
    (inclusive; `from` after `to` is 400). Ordering: newest first
    (`-created_at`, `-id`). Use `?summary=true` for aggregate counts and order
    INR values across the filtered queryset, independent of pagination.
    """

    permission_classes = [IsAuthenticated]
    pagination_class = BoundedPageNumberPagination

    def get_serializer_class(self):
        return SalesOrderCreateSerializer if self.request.method == "POST" else SalesOrderListSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.method != "GET":
            return context
        company = active_companies_for_user(self.request.user).filter(pk=self.kwargs["company_id"]).first()
        if company is None:
            return context
        # Page queryset ids are not known yet here; filled in list() below when paginating.
        context.setdefault("sample_qty_by_order", {})
        context.setdefault("sample_unit_by_order", {})
        return context

    def list(self, request, *args, **kwargs):
        if request.query_params.get("summary") == "true":
            orders = self.get_queryset().order_by()
            open_order = ~Q(workflow_stage__in=("DISPATCHED", "COMPLETED"))
            counts = orders.aggregate(
                total=Count("id"),
                pending=Count("id", filter=open_order),
                overdue=Count("id", filter=open_order & Q(requested_delivery_date__lt=business_today())),
            )
            amounts = SalesOrderLine.objects.filter(
                sales_order_id__in=orders.filter(currency="INR").values("pk"),
            ).aggregate(
                order_value=Sum("line_amount", default=0),
                confirmed_value=Sum(
                    "line_amount", filter=Q(sales_order__status=SalesOrder.Status.CONFIRMED), default=0,
                ),
            )
            return Response({**counts, **{key: str(value) for key, value in amounts.items()}})
        response = super().list(request, *args, **kwargs)
        company = _get_company_for_action(request, self.kwargs["company_id"], SALES_ORDERS_VIEW)
        results = response.data.get("results") if isinstance(response.data, dict) else None
        if not results:
            return response
        order_ids = [row.get("id") for row in results if row.get("id")]
        allocated = official_order_batch_numbers(company, order_ids)
        numbers = order_batch_numbers(company, order_ids, official_numbers=allocated)
        for row in results:
            row["batch_number"] = numbers.get(row["id"])
        if request.query_params.get("production_completed") == "true":
            completed = {
                status["order_id"]: status
                for status in ProductionOrderStatus.objects.filter(
                    company=company, order_id__in=[str(oid) for oid in order_ids]
                ).values(
                    "order_id", "batch_no", "bmr_status", "production_status",
                    "qa_status", "qa_remark", "in_records", "dispatch_status", "coa_returned",
                )
            }
            for row in results:
                production = completed.get(str(row["id"]), {})
                row["production"] = production
                official = allocated.get(row["id"], [])
                row["production_batch_no"] = (
                    official[0] if len(official) == 1 else production.get("batch_no", "")
                )
            return response

        section_flags = order_section_flags(order_ids)
        for row in results:
            row["official_batch_numbers"] = allocated.get(row["id"], [])
            flags = section_flags.get(row.get("id"), {})
            row["has_batch_plan"] = flags.get("has_batch_plan", False)
            row["has_store_prep"] = flags.get("has_store_prep", False)
        try:
            from apps.quality.control_sample_services import sample_qty_by_sales_order
            from apps.quality.models import ControlSample

            totals = sample_qty_by_sales_order(company=company, sales_order_ids=order_ids)
            units = {}
            for sample in (
                ControlSample.objects.filter(company=company, sales_order_id__in=order_ids)
                .exclude(status=ControlSample.Status.DISPOSED)
                .order_by("sales_order_id", "id")
            ):
                units.setdefault(sample.sales_order_id, sample.unit)
            for row in results:
                oid = row.get("id")
                total = totals.get(oid)
                row["sample_qty"] = str(total) if total is not None else None
                row["sample_unit"] = units.get(oid)
        except Exception:
            pass
        return response

    def get_queryset(self):
        company = _get_company_for_action(self.request, self.kwargs["company_id"], SALES_ORDERS_VIEW)
        params = self.request.query_params
        queryset = _sales_order_queryset().filter(company=company)
        if params.get("production_completed") == "true":
            completed = ProductionOrderStatus.objects.filter(
                company=company,
                order_id=Cast(OuterRef("pk"), output_field=CharField()),
                production_status__iexact="Completed",
            )
            queryset = queryset.filter(Exists(completed))


        search = params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(reference__icontains=search)
                | Q(customer__name__icontains=search)
                | Q(customer__code__icontains=search)
                | Q(customer_order_reference__icontains=search)
            )

        customer_param = params.get("customer")
        if customer_param is not None:
            queryset = queryset.filter(customer_id=parse_int_filter(customer_param, field="customer"))

        date_from = params.get("order_date_from")
        date_to = params.get("order_date_to")
        parsed_from = _parse_date_filter(date_from, field="order_date_from") if date_from is not None else None
        parsed_to = _parse_date_filter(date_to, field="order_date_to") if date_to is not None else None
        if parsed_from and parsed_to and parsed_from > parsed_to:
            raise exceptions.ValidationError({"order_date_from": "Must not be after order_date_to."})
        if parsed_from:
            queryset = queryset.filter(order_date__gte=parsed_from)
        if parsed_to:
            queryset = queryset.filter(order_date__lte=parsed_to)

        if params.get("active_only") == "true":
            queryset = queryset.exclude(workflow_stage__in=("DISPATCHED", "IN_RECORDS"))

        product_type = params.get("product_type", "").strip()
        if product_type:
            matching_lines = SalesOrderLine.objects.filter(
                Q(product_type_snapshot__icontains=product_type)
                | Q(product_name_snapshot__icontains=product_type)
            ).values("sales_order_id")
            queryset = queryset.filter(pk__in=matching_lines)

        stage = params.get("workflow_stage", "").strip().upper()
        deadline = params.get("deadline", "").strip().upper()
        if stage or deadline == "OVERDUE":
            queryset = queryset.alias(effective_stage=Coalesce(NullIf("workflow_stage", Value("")), "status"))
        if stage:
            if stage not in WORKFLOW_STAGES:
                raise exceptions.ValidationError({"workflow_stage": "Unknown order stage."})
            queryset = queryset.filter(effective_stage=stage)

        if deadline:
            today = timezone.localdate()
            due_window_end = today + datetime.timedelta(days=7)
            queryset = queryset.alias(
                due_date=Coalesce("requested_delivery_date", "planned_manufacturing_date", "order_date")
            )
            if deadline == "DUE_SOON":
                queryset = queryset.filter(due_date__range=(today, due_window_end))
            elif deadline == "OVERDUE":
                queryset = queryset.filter(due_date__lt=today).exclude(effective_stage="COMPLETED")
            elif deadline == "ON_TIME":
                queryset = queryset.filter(due_date__gt=due_window_end)
            else:
                raise exceptions.ValidationError({"deadline": "Unknown deadline filter."})

        return queryset.order_by("-created_at", "-id")

    def create(self, request, *args, **kwargs):
        company = _get_company_for_action(request, self.kwargs["company_id"], SALES_ORDERS_VIEW, SALES_ORDERS_CREATE)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            sales_order = create_sales_order(actor=request.user, company=company, **serializer.validated_data)
        except DjangoValidationError as exc:
            raise translate_django_validation_error(exc) from exc
        sales_order = _sales_order_queryset().get(pk=sales_order.pk)
        return Response(_serialize_order(company, sales_order), status=201)


@method_decorator(never_cache, name="dispatch")
class SalesOrderDetailView(APIView):
    """GET: `sales_orders.view`. PATCH: `sales_orders.view` + `sales_orders.edit`.
    No DELETE and no lifecycle endpoint exists.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, company_id, sales_order_id):
        company = _get_company_for_action(request, company_id, SALES_ORDERS_VIEW)
        sales_order = get_object_or_404(_sales_order_queryset(), pk=sales_order_id, company=company)
        return Response(_serialize_order(company, sales_order))

    def delete(self, request, company_id, sales_order_id):
        """DRAFT orders with no batch plans only. `expected_version` is a required
        query parameter. Requires sales_orders.view and sales_orders.delete.
        """
        company = _get_company_for_action(request, company_id, SALES_ORDERS_VIEW, SALES_ORDERS_DELETE)
        raw = request.query_params.get("expected_version")
        try:
            expected_version = int(raw)
        except (TypeError, ValueError):
            raise exceptions.ValidationError({"expected_version": "Required integer query parameter."})
        try:
            delete_sales_order(
                actor=request.user, company=company, sales_order_id=sales_order_id, expected_version=expected_version
            )
        except DjangoValidationError as exc:
            raise translate_django_validation_error(exc) from exc
        return Response(status=204)

    def patch(self, request, company_id, sales_order_id):
        company = _get_company_for_action(request, company_id, SALES_ORDERS_VIEW, SALES_ORDERS_EDIT)
        sales_order = get_object_or_404(SalesOrder, pk=sales_order_id, company=company)
        payload = request.data if isinstance(request.data, dict) else {}
        stage_keys = {"status", "workflow_stage", "expected_version"}
        if set(payload.keys()) <= stage_keys and ("status" in payload or "workflow_stage" in payload):
            try:
                expected_version = int(payload.get("expected_version"))
            except (TypeError, ValueError):
                raise exceptions.ValidationError({"expected_version": "A valid integer is required."})
            try:
                sales_order = set_workflow_stage(
                    sales_order_id=sales_order.id,
                    expected_version=expected_version,
                    stage=payload.get("workflow_stage", payload.get("status")),
                )
            except DjangoValidationError as exc:
                raise translate_django_validation_error(exc) from exc
            sales_order = _sales_order_queryset().get(pk=sales_order.pk)
            return Response(_serialize_order(company, sales_order))
        serializer = SalesOrderUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        expected_version = data.pop("expected_version")
        try:
            sales_order = update_sales_order(
                actor=request.user, sales_order_id=sales_order.id, expected_version=expected_version, data=data
            )
        except DjangoValidationError as exc:
            raise translate_django_validation_error(exc) from exc
        sales_order = _sales_order_queryset().get(pk=sales_order.pk)
        return Response(_serialize_order(company, sales_order))


@method_decorator(never_cache, name="dispatch")
class SalesOrderWorkflowStageView(APIView):
    """PATCH `sales_orders.view` + `sales_orders.edit`.
    Dedicated endpoint for changing the workflow stage of a sales order.
    Accepts: { workflow_stage, expected_version }.
    Does NOT touch `status` (DRAFT/CONFIRMED) - only the display stage.
    """

    permission_classes = [IsAuthenticated]

    def patch(self, request, company_id, sales_order_id):
        company = _get_company_for_action(request, company_id, SALES_ORDERS_VIEW, SALES_ORDERS_EDIT)
        sales_order = get_object_or_404(SalesOrder, pk=sales_order_id, company=company)

        # Accept workflow_stage or status (alias) as the stage value
        stage = (
            request.data.get("workflow_stage")
            or request.data.get("status")
        )
        raw_version = request.data.get("expected_version")
        try:
            expected_version = int(raw_version)
        except (TypeError, ValueError):
            # If version is missing, use the current order version (safe read)
            expected_version = sales_order.version

        try:
            sales_order = set_workflow_stage(
                sales_order_id=sales_order.id,
                expected_version=expected_version,
                stage=stage,
            )
        except DjangoValidationError as exc:
            raise translate_django_validation_error(exc) from exc

        sales_order = _sales_order_queryset().get(pk=sales_order.pk)
        return Response(_serialize_order(company, sales_order))

@method_decorator(never_cache, name="dispatch")
class SalesOrderConfirmationPreviewView(APIView):
    """GET only, `sales_orders.view` - exactly the same access as order
    detail; reveals no additional authority. Strictly read-only: no
    status/version change, no audit event, no stock/batch/production
    effect, and no confirm/cancel permission or endpoint exists. The
    response is informational and can be stale immediately; a future
    confirmation command must revalidate in a transaction against the
    reviewed `order.version`. See apps.sales_orders.preview.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, company_id, sales_order_id):
        company = _get_company_for_action(request, company_id, SALES_ORDERS_VIEW)
        order = get_object_or_404(_sales_order_queryset(), pk=sales_order_id, company=company)
        policy = SalesOrderConfirmationPolicy.objects.filter(company=company).first()
        return Response(
            build_confirmation_preview(
                order,
                actor=request.user,
                actor_has_confirm_permission=user_has_permission(request.user, company, SALES_ORDERS_CONFIRM),
                policy=policy,
            )
        )


@method_decorator(never_cache, name="dispatch")
class SalesOrderConfirmView(APIView):
    """POST `sales_orders.view` + `sales_orders.confirm` (explicit
    permission assignment only - never a role name, `is_staff` or
    `is_superuser`). Body: `{"expected_version": <reviewed version>}`.
    See apps.sales_orders.services.confirm_sales_order for the transaction,
    locking, retry and idempotency rules. No unconfirm/cancel/amend
    endpoint exists.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, company_id, sales_order_id):
        company = _get_company_for_action(request, company_id, SALES_ORDERS_VIEW, SALES_ORDERS_CONFIRM)
        get_object_or_404(SalesOrder, pk=sales_order_id, company=company)
        serializer = SalesOrderConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = confirm_sales_order(
            actor=request.user,
            company_id=company.id,
            sales_order_id=sales_order_id,
            expected_version=serializer.validated_data["expected_version"],
        )
        return Response(_serialize_order(company, _sales_order_queryset().get(pk=order.pk)))


def _policy_representation(company, policy):
    return {
        "company_id": company.id,
        "status": policy_status(policy),
        "version": policy.version if policy is not None else 0,
        "allow_self_confirmation": policy.allow_self_confirmation if policy else None,
        "allow_zero_price_lines": policy.allow_zero_price_lines if policy else None,
        "allow_past_requested_delivery_dates": policy.allow_past_requested_delivery_dates if policy else None,
        "created_by_id": policy.created_by_id if policy else None,
        "created_at": policy.created_at if policy else None,
        "updated_by_id": policy.updated_by_id if policy else None,
        "updated_at": policy.updated_at if policy else None,
    }


@method_decorator(never_cache, name="dispatch")
class ConfirmationPolicyView(APIView):
    """Active-superuser configuration (the project's existing convention
    for configuration endpoints). GET returns the policy or a
    NOT_CONFIGURED shell with `version: 0`; PATCH creates/updates it with
    `expected_version` (0 to create). Operational users cannot read or
    change it here (they see only the effective values through the order
    review). Being able to configure the policy grants NO confirmation
    authority - that is the separate `sales_orders.confirm` company
    permission.
    """

    permission_classes = [IsActiveSuperuser]

    def get(self, request, company_id):
        company = get_object_or_404(Company, pk=company_id)
        policy = SalesOrderConfirmationPolicy.objects.filter(company=company).first()
        return Response(_policy_representation(company, policy))

    def patch(self, request, company_id):
        company = get_object_or_404(Company, pk=company_id)
        serializer = ConfirmationPolicyUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        expected_version = data.pop("expected_version")
        try:
            policy = update_confirmation_policy(
                actor=request.user, company=company, expected_version=expected_version, data=data
            )
        except DjangoValidationError as exc:
            raise translate_django_validation_error(exc) from exc
        return Response(_policy_representation(company, policy))
