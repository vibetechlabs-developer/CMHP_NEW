from decimal import Decimal

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.db.models import CharField, Exists, OuterRef, Q, Value
from django.db.models.functions import Cast, Coalesce, NullIf
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.audit.services import record
from apps.batch_plans.models import BatchPlan
from apps.bmr.models import BMRDocument, ProductionOrderStatus
from apps.products.models import Product
from apps.quality.models import ControlSample
from apps.sales_orders.confirmation import business_today
from apps.sales_orders.models import SalesOrder


def produced_sample_batches(company):
    plans = BatchPlan.objects.filter(company=company, number_allocation__isnull=False).annotate(
        order_key=Cast("sales_order_line__sales_order_id", CharField()),
        sample_product_code=Coalesce(
            NullIf("sales_order_line__product_code_snapshot", Value("")), "sales_order_line__product__code",
        ),
    )
    completed_orders = ProductionOrderStatus.objects.filter(
        company=company, order_id=OuterRef("order_key"), production_status="Completed",
    )
    finalized_bmr = BMRDocument.objects.filter(
        company=company, order_id=OuterRef("order_key"),
        batch_no=OuterRef("number_allocation__number"), is_draft=False,
    )
    other_numbered_plans = BatchPlan.objects.filter(
        company=company,
        sales_order_line__sales_order_id=OuterRef("sales_order_line__sales_order_id"),
        number_allocation__isnull=False,
    ).exclude(pk=OuterRef("pk"))
    return plans.alias(
        batch_completed=Exists(completed_orders.filter(batch_no=OuterRef("number_allocation__number"))),
        order_completed=Exists(completed_orders),
        completed_without_number=Exists(completed_orders.filter(batch_no="")),
        has_other_numbered_plan=Exists(other_numbered_plans),
        bmr_finalized=Exists(finalized_bmr),
    ).filter(
        Q(quality_case__packaging_complete=True)
        | Q(batch_completed=True)
        | Q(order_completed=True, bmr_finalized=True)
        | Q(completed_without_number=True, has_other_numbered_plan=False)
    )


def retention_sample_for_batch(company):
    return ControlSample.objects.filter(company=company, sample_type=ControlSample.SampleType.RETENTION)


@transaction.atomic
def create_control_sample(
    *,
    actor,
    company,
    batch_no,
    product_name,
    sample_qty,
    product_id=None,
    sales_order_id=None,
    batch_plan_id=None,
    product_code="",
    pack_size="",
    unit="Bottles",
    sample_type=ControlSample.SampleType.RETENTION,
    storage_location="",
    ar_no="",
    mfg_date=None,
    exp_date=None,
    tested_by="",
    notes="",
    deduct_fg=False,
):
    if sample_type == ControlSample.SampleType.RETENTION and exp_date is None:
        raise DjangoValidationError({"exp_date": "Enter the product expiry date for this retention sample."})
    if mfg_date and exp_date and exp_date < mfg_date:
        raise DjangoValidationError({"exp_date": "Product expiry date must be on or after the manufacturing date."})

    product = None
    if product_id:
        product = get_object_or_404(Product, pk=product_id, company=company)
        product_code = product_code or product.code
        product_name = product_name or product.name
        pack_size = pack_size or (product.pack_size or "")

    sales_order = None
    if sales_order_id:
        sales_order = get_object_or_404(SalesOrder, pk=sales_order_id, company=company)

    batch_plan = None
    if batch_plan_id:
        batch_plan = get_object_or_404(BatchPlan.objects.select_for_update(), pk=batch_plan_id, company=company)
        if not produced_sample_batches(company).filter(pk=batch_plan.pk).exists():
            raise DjangoValidationError({"batch_plan_id": "Select a completed production batch with an official batch number."})
        line = batch_plan.sales_order_line
        product = line.product
        sales_order = line.sales_order
        batch_no = batch_plan.number_allocation.number
        product_code = line.product_code_snapshot or product.code
        product_name = line.product_name_snapshot or product.name
        pack_size = batch_plan.packing_size_note or product.pack_size
        if sample_type == ControlSample.SampleType.RETENTION and retention_sample_for_batch(company).filter(
            Q(batch_plan=batch_plan) | Q(batch_plan__isnull=True, batch_no=batch_no, product_code=product_code)
        ).exists():
            raise DjangoValidationError({"batch_plan_id": "A retention sample is already recorded for this batch. Refresh the register to view it."})
        deduct_fg = False

    try:
        qty = Decimal(str(sample_qty))
    except Exception as exc:
        raise DjangoValidationError({"sample_qty": "Must be a valid positive decimal."}) from exc
    if qty <= 0:
        raise DjangoValidationError({"sample_qty": "Sample quantity must be greater than zero."})

    sample = ControlSample(
        company=company,
        product=product,
        sales_order=sales_order,
        batch_plan=batch_plan,
        batch_no=(batch_no or "").strip(),
        product_code=(product_code or "").strip(),
        product_name=(product_name or "").strip(),
        pack_size=(pack_size or "").strip(),
        sample_qty=qty,
        unit=(unit or "Bottles").strip() or "Bottles",
        sample_type=sample_type or ControlSample.SampleType.RETENTION,
        storage_location=(storage_location or "").strip(),
        ar_no=(ar_no or "").strip(),
        mfg_date=mfg_date,
        exp_date=exp_date,
        tested_by=(tested_by or "").strip(),
        notes=(notes or "").strip(),
        fg_deducted=bool(deduct_fg),
        created_by=actor,
    )
    sample.save()

    record(
        actor=actor,
        action="control_sample.created",
        target_type="control_sample",
        target_id=sample.id,
        company=company,
        after={
            "batch_no": sample.batch_no,
            "product_name": sample.product_name,
            "sample_qty": str(sample.sample_qty),
            "sales_order_id": sample.sales_order_id,
            "fg_deducted": sample.fg_deducted,
        },
    )
    return sample


@transaction.atomic
def update_control_sample(*, actor, company, sample_id, data):
    sample = get_object_or_404(ControlSample.objects.select_for_update(), pk=sample_id, company=company)
    if sample.status == ControlSample.Status.DISPOSED:
        raise DjangoValidationError({"detail": "A disposed control sample cannot be edited."})

    if (
        sample.sample_type == ControlSample.SampleType.RETENTION
        and data.get("sample_type", sample.sample_type) != sample.sample_type
    ):
        raise DjangoValidationError({"sample_type": "A retention sample cannot be changed to another sample type."})

    before = {field: str(getattr(sample, field, "") or "") for field in data}
    for field in (
        "storage_location", "ar_no", "tested_by", "notes", "pack_size", "unit",
        "mfg_date", "exp_date", "sample_type",
    ):
        if field in data:
            setattr(sample, field, data[field])
    if "sample_qty" in data:
        qty = Decimal(str(data["sample_qty"]))
        if qty <= 0:
            raise DjangoValidationError({"sample_qty": "Sample quantity must be greater than zero."})
        sample.sample_qty = qty
    if sample.mfg_date and sample.exp_date and sample.exp_date < sample.mfg_date:
        raise DjangoValidationError({"exp_date": "Product expiry date must be on or after the manufacturing date."})
    sample.save()

    record(
        actor=actor,
        action="control_sample.updated",
        target_type="control_sample",
        target_id=sample.id,
        company=company,
        before=before,
        after={field: str(getattr(sample, field, "") or "") for field in data},
    )
    return sample


@transaction.atomic
def delete_control_sample(*, actor, company, sample_id):
    sample = get_object_or_404(ControlSample.objects.select_for_update(), pk=sample_id, company=company)
    if sample.status == ControlSample.Status.DISPOSED:
        raise DjangoValidationError({"detail": "A disposed control sample cannot be deleted."})
    if sample.sample_type == ControlSample.SampleType.RETENTION:
        raise DjangoValidationError({"detail": "Retention samples must be discarded after expiry."})
    record(
        actor=actor,
        action="control_sample.deleted",
        target_type="control_sample",
        target_id=sample.id,
        company=company,
        before={
            "batch_no": sample.batch_no,
            "batch_plan_id": sample.batch_plan_id,
            "product_name": sample.product_name,
            "sample_qty": str(sample.sample_qty),
            "unit": sample.unit,
            "storage_location": sample.storage_location,
        },
    )
    sample.delete()


@transaction.atomic
def dispose_control_sample(*, actor, company, sample_id, remarks=""):
    sample = get_object_or_404(ControlSample.objects.select_for_update(), pk=sample_id, company=company)
    if sample.status == ControlSample.Status.DISPOSED:
        return sample
    if sample.sample_type == ControlSample.SampleType.RETENTION and (
        not sample.exp_date or sample.exp_date >= business_today()
    ):
        raise DjangoValidationError({"detail": "A retention sample can only be discarded after its product expiry date."})

    before = {"status": sample.status}
    sample.status = ControlSample.Status.DISPOSED
    sample.disposed_by = actor
    sample.disposed_at = timezone.now()
    sample.disposal_remarks = (remarks or "").strip()
    sample.save(
        update_fields=["status", "disposed_by", "disposed_at", "disposal_remarks", "updated_at"]
    )
    record(
        actor=actor,
        action="control_sample.disposed",
        target_type="control_sample",
        target_id=sample.id,
        company=company,
        before=before,
        after={"status": sample.status, "disposal_remarks": sample.disposal_remarks},
    )
    return sample


def sample_qty_by_sales_order(*, company, sales_order_ids):
    """Sum non-disposed control sample qty per sales order id."""
    from django.db.models import Sum

    rows = (
        ControlSample.objects.filter(company=company, sales_order_id__in=sales_order_ids)
        .exclude(status=ControlSample.Status.DISPOSED)
        .values("sales_order_id")
        .annotate(total=Sum("sample_qty"))
    )
    return {row["sales_order_id"]: row["total"] for row in rows}
