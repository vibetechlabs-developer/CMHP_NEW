"""Offline QA fixture generator and independent normalized Day Book comparison. No network."""
import argparse
import json
from decimal import Decimal
from pathlib import Path

from tally_reconcile import compare

COMPANY = "CMHP PHARMA TEST"
MASTERS = {
    "customer": ("QA Buyer", "Sundry Debtors"),
    "supplier": ("QA Supplier", "Sundry Creditors"),
    "sales": ("QA Sales", "Sales Accounts"),
    "purchase": ("QA Purchase", "Purchase Accounts"),
    "cgst": ("QA Output CGST", "Duties & Taxes"),
    "sgst": ("QA Output SGST", "Duties & Taxes"),
    "igst": ("QA Output IGST", "Duties & Taxes"),
    "input_cgst": ("QA Input CGST", "Duties & Taxes"),
    "input_sgst": ("QA Input SGST", "Duties & Taxes"),
    "input_igst": ("QA Input IGST", "Duties & Taxes"),
    "discount": ("QA Discount", "Indirect Expenses"),
    "rounding": ("QA Round Off", "Indirect Expenses"),
}
CONFIG = {role: v[0] for role, v in MASTERS.items()}
CONFIG["company"] = COMPANY

# Independent acceptance values in INR. Items are (gross, GST percent, discount percent).
CASES = [
    ("S18", "Sales", "Local", [(1000, 18, 0)], "1000", "90", "90", "0", "0", "0", "1180"),
    ("P18", "Purchase", "Local", [(1000, 18, 0)], "1000", "90", "90", "0", "0", "0", "1180"),
    ("IG", "Sales", "IGST", [(1000, 18, 0)], "1000", "0", "0", "180", "0", "0", "1180"),
    ("MIX", "Sales", "Local", [(500, 5, 0), (500, 12, 0)], "1000", "42.50", "42.50", "0", "0", "0", "1085"),
    ("DISC", "Sales", "Local", [(1000, 18, 10)], "900", "81", "81", "0", "100", "0", "1062"),
    ("ROUND", "Sales", "Local", [(101, 18, 0)], "101", "9.09", "9.09", "0", "0", "-0.18", "119"),
]


def fixtures():
    for suffix, kind, tax, items, base, cgst, sgst, igst, discount, rounding, total in CASES:
        buy = kind == "Purchase"
        party = CONFIG["supplier" if buy else "customer"]
        sign = -1 if buy else 1
        number = "CMHP-QA3-" + suffix
        lines = [dict(name=f"QA ITEM {i}", qty="1", rate=str(price), disc=str(disc), gst=str(rate))
                 for i, (price, rate, disc) in enumerate(items, 1)]
        draft = dict(kind=kind, number=number, party=party, date="2026-04-01", tax=tax,
                     round_off=rounding, total=total, items=lines)
        entries = [dict(role="party", ledger=party, amount=f"{-sign * Decimal(total):.2f}")]
        for role, amount in [(kind.lower(), base), ("rounding", rounding), ("cgst", cgst),
                             ("sgst", sgst), ("igst", igst)]:
            if not Decimal(amount):
                continue
            if buy and role in ("cgst", "sgst", "igst"):
                role = "input_" + role
            entries.append(dict(role=role, ledger=CONFIG[role], amount=f"{sign * Decimal(amount):.2f}"))
        expected = dict(kind=kind, reference=number, party=party, date=draft["date"], total=total,
                        taxable=base, cgst=cgst, sgst=sgst, igst=igst, discount=discount,
                        rounding=rounding, entries=entries)
        yield draft, expected


def reconcile(receipts, daybook):
    expected = [row for _, row in fixtures()]
    if not isinstance(daybook, list) or not isinstance(receipts, dict):
        raise ValueError("Expected a Day Book array and a reference-to-number receipt object.")
    if set(receipts) != {x["reference"] for x in expected}:
        raise ValueError("Missing or unexpected ERP verification receipts.")
    for row in daybook:
        if row.get("cancelled") is not False:
            raise ValueError("Cancellation or missing cancellation evidence.")
        number = row.get("voucher")
        if not isinstance(number, str) or not number.strip() or receipts.get(row["reference"]) != number:
            raise ValueError("Voucher number missing or inconsistent with ERP read-back.")
    return compare(expected, daybook)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "compare"])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    folder = args.folder
    if args.action == "prepare":
        folder.mkdir(parents=True, exist_ok=False)
        drafts, expected = zip(*fixtures())
        for name, data in [("masters", MASTERS), ("drafts", drafts), ("expected", expected)]:
            (folder / (name + ".json")).write_text(json.dumps(data, indent=2), encoding="utf8")
        print("Prepared synthetic inputs only. No Tally request.")
        return
    def load(name):
        return json.loads((folder / name).read_text(encoding="utf-8-sig"), parse_float=Decimal)
    differences = reconcile(load("receipts.json"), load("daybook.json"))
    print("\n".join(differences) or "Supplied figures agree. Independent review still required.")
    raise SystemExit(bool(differences))


if __name__ == "__main__":
    main()
