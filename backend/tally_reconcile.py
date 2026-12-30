"""Compare two normalized single-company, single-FY JSON arrays without database access."""
import json
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path


def summarize(rows):
    totals, references, balances = Counter(), Counter(), Counter()
    for row in rows:
        kind = row["kind"]
        if kind not in {"Sales", "Purchase"}:
            raise ValueError("Expected Sales or Purchase")
        key = (kind, row["reference"], row["party"], row["date"])
        fields = ("total", "taxable", "cgst", "sgst", "igst", "discount", "rounding")
        values = tuple(Decimal(str(row[k])) for k in fields)
        lines = sorted((x["ledger"], Decimal(str(x["amount"]))) for x in row["entries"])
        if not lines or not all(v.is_finite() for v in values) or sum(v for _, v in lines):
            raise ValueError(f"Invalid or unbalanced input for {key}")
        references[key, values, tuple(lines)] += 1
        totals[kind + " count"] += 1
        for name, value in zip(fields, values):
            totals[kind + " " + name] += value
        for ledger, value in lines:
            balances[ledger] += value
    return totals, references, balances


def compare(erp, tally):
    differences = []
    for label, left, right in zip(("period", "document", "net movement"), summarize(erp), summarize(tally)):
        for key in sorted(left.keys() | right.keys()):
            if left[key] != right[key]:
                differences.append(f"{label} {key} ERP={left[key]} Tally={right[key]}")
    return differences


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python tally_reconcile.py erp.json tally.json")
    result = compare(*(json.loads(Path(p).read_text(encoding="utf-8"), parse_float=Decimal)
                       for p in sys.argv[1:]))
    print("\n".join(result) or "No differences in supplied records")
    sys.exit(bool(result))
