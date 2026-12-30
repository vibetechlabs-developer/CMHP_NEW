"""Fail-closed subset for ordinary domestic goods. Finance owns the deployment manifest."""
import hashlib
import json
import re
from datetime import date
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder

from apps.sales_orders.models import SalesOrder
from .models import DocumentRevision, DispatchRecord, OrderDocumentRecord, ProductionOrderStatus
from .tally_sales import Blocked

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
STATES = {f"{i:02}" for i in range(1, 39)} - {"25", "28"}


def require(condition):
    if not condition:
        raise Blocked("Check finance-approved GST registration, supply and ledger evidence.")


def gstin(value, state):
    require(state in STATES and isinstance(value, str) and value.startswith(state)
            and re.fullmatch(r"[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[A-Z0-9]", value))
    total = 0
    for i, char in enumerate(value[:-1]):
        total += sum(divmod(ALPHABET.index(char) * (1 + i % 2), 36))
    require(value[-1] == ALPHABET[-total % 36])


def registration(profile, supplier=False):
    require(profile["state"] in STATES)
    if profile["registration"] == "unregistered" and not supplier:
        require(profile["gstin"] == "")
    else:
        require(profile["registration"] == "regular")
        gstin(profile["gstin"], profile["state"])


def approve(bill, sheet, policy, customer):
    try:
        supplier = policy["supplier"]
        party = policy["customers"][str(customer.pk)]
        require(policy["approval"].strip() and policy["company"] == bill["company"])
        require(date.fromisoformat(policy["from"]) <= date.fromisoformat(bill["date"])
                <= date.fromisoformat(policy["through"]))
        registration(supplier, supplier=True)
        registration(party)
        require(supplier["gstin"] == sheet["company_gstin"] and supplier["state"] == sheet["supplier_code"])
        for prefix, state in (("supplier", supplier["state"]), ("buyer", party["state"]), ("consignee", party["state"])):
            label = sheet.get(prefix + "_state", "").strip().upper()
            if label:
                require(policy["places"][label] == state)
        require(party["name"] == bill["party"] == customer.name and customer.gst_number == party["gstin"])
        for prefix in ("buyer", "consignee"):
            require(sheet[prefix + "_code"] == party["state"]
                    and sheet.get(prefix + "_gstin", "") == party["gstin"])
        place = policy["places"][sheet["place_of_supply"].strip().upper()]
        require(place == party["state"] and party["supply"] == "domestic_goods")
        if place != supplier["state"]:
            raise Blocked("Inter-state supply requires an approved IGST export path.")
        require(place not in {"04", "26", "31", "35", "38"})
        require(not Decimal(str(sheet.get("postage_packing") or 0)))
        require(not any(sheet.get(k) for k in ("is_export", "export_type", "reverse_charge", "is_sez")))
        for line in sheet["lines"]:
            if not line.get("description"):
                continue
            hsn = str(line["hsn"]).strip()
            require(re.fullmatch(r"[0-9]{4}(?:[0-9]{2}){0,2}", hsn))
            rule = policy["hsn"][hsn]
            rate = Decimal(str(rule["rate"]))
            require((rule["classification"] == "taxable" and 0 < rate <= 100)
                    or (rule["classification"] == "exempt" and rate == 0))
            require(all(Decimal(str(line.get(k) or 0)) * 2 == rate for k in ("cgst_rate", "sgst_rate")))
        evidence = {}
        for entry in bill["entries"]:
            role = entry["role"]
            master = party if role == "party" else policy["ledgers"][role]
            require(master["name"] == entry["ledger"] and master["guid"].strip())
            if role == "sales":
                require(master["classification"] == "domestic_goods")
            if role in ("cgst", "sgst"):
                require(master["classification"] == "output_" + role)
            evidence[role] = master["guid"]
        require(len(set(evidence.values())) == len(evidence))
        bill["masters"] = evidence
        bill["approval"] = policy["approval"]
    except (KeyError, AttributeError, TypeError, InvalidOperation, ValueError) as exc:
        if isinstance(exc, Blocked):
            raise
        raise Blocked("Missing or invalid finance approval. Posting disabled.") from exc


def source(company, doc_id, lock=False):
    def rows(model):
        return model.objects.select_for_update() if lock else model.objects.all()

    def one(query):
        found = list(query[:2])
        if len(found) != 1:
            raise Blocked("Dispatch eligibility changed. Review required.")
        return found[0]

    rev = one(rows(DocumentRevision).filter(company=company, kind="invoice", document_id=doc_id,
                                            payload__dispatch_id__isnull=False))
    p = rev.payload
    key = dict(company=company, order_id=p["order_id"])
    order = one(rows(SalesOrder).select_related("customer").filter(
        company=company, customer__is_active=True, pk=p["order_id"], status="CONFIRMED", workflow_stage="DISPATCHED", currency="INR"))
    one(rows(ProductionOrderStatus).filter(**key, dispatch_status="YES", physically_dispatched=True,
                                           is_dispatch_confirmed=True))
    live = one(rows(OrderDocumentRecord).filter(**key, pk=doc_id, doc_type="INVOICE", sub_type="",
                                                version=rev.version, status="COMPLETED"))
    dispatch = one(rows(DispatchRecord).filter(**key, pk=p["dispatch_id"], batch_no=p["batch_no"]))
    lines = dispatch.lines.order_by("pk")
    shipment = list((lines.select_for_update() if lock else lines).values())
    if not shipment or p["state"] != "COMPLETED" or live.data != p["data"] or order.customer.company_id != company.pk:
        raise Blocked("Dispatch or invoice changed. Review required.")
    proof = [rev.pk, rev.version, p, order.customer_id, order.customer.name, order.customer.gst_number,
             dispatch.order_reference, dispatch.dispatched_at, dispatch.notes, dispatch.product_name,
             dispatch.product_type, dispatch.order_date, dispatch.dispatched_by_id, shipment]
    digest = hashlib.sha256(json.dumps(proof, cls=DjangoJSONEncoder, sort_keys=True).encode()).hexdigest()
    return rev, order.customer, {"id": doc_id, "digest": digest}


def issued(company, doc_id, config):
    from .tally_sales import invoice
    rev, customer, proof = source(company, doc_id)
    data = rev.payload["data"]
    bill = invoice(data, customer.name, config)
    approve(bill, data["sheetData"], settings.TALLY_FINANCE.get(company.code, {}), customer)
    bill["source"] = proof
    return rev, bill
