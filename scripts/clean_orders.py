#!/usr/bin/env python3
"""Clean a messy orders CSV and write a rejection report.

Usage:
    python3 clean_orders.py input.csv output_clean.csv report.md

Expected columns (aliases accepted, case/space-insensitive):
    order_id | customer | email | order_date | amount | status
Aliases: id/order_no, name/customer_name, mail, date, total/price, state.

Rules: dedupe by order_id (first wins), validate email/amount/date,
normalise dates to ISO and amounts to plain 2-decimal numbers.
Rows that fail are rejected with a reason in the report — missing data
is never invented. Paid total counts clean rows with status "paid" only.
Pure Python 3.10+ standard library.
"""
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

ALIASES = {
    "order_id": ("order_id", "id", "order_no", "order_number"),
    "customer": ("customer", "name", "customer_name"),
    "email": ("email", "mail", "e_mail"),
    "order_date": ("order_date", "date", "ordered_at"),
    "amount": ("amount", "total", "price", "amount_usd"),
    "status": ("status", "state"),
}
DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def norm_header(h):
    return re.sub(r"[^a-z0-9]+", "_", (h or "").strip().lower()).strip("_")


def map_columns(fieldnames):
    found = {}
    normed = {norm_header(f): f for f in fieldnames or []}
    for canonical, aliases in ALIASES.items():
        for alias in aliases:
            if alias in normed:
                found[canonical] = normed[alias]
                break
    missing = [c for c in ALIASES if c not in found]
    if missing:
        raise SystemExit(
            "ERROR: missing required column(s): " + ", ".join(missing)
            + "\nFound columns: " + ", ".join(fieldnames or [])
            + "\nRename your columns to match the sample, or see README 'Renaming columns'."
        )
    return found


def parse_date(v):
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(v.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    return None


def parse_amount(v):
    cleaned = re.sub(r"[^0-9.\-]", "", v.replace(",", ""))
    try:
        return round(float(cleaned), 2)
    except ValueError:
        return None


def main(inp, outp, report):
    with open(inp, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = map_columns(reader.fieldnames)
        rows = list(reader)

    seen, clean, rejected = set(), [], []
    for i, r in enumerate(rows, start=2):  # line 1 is the header
        get = lambda c: (r.get(cols[c]) or "").strip()
        oid = get("order_id")
        label = oid or f"line {i}"
        if not oid:
            rejected.append((label, "missing order_id")); continue
        if oid in seen:
            rejected.append((label, "duplicate order_id")); continue
        seen.add(oid)
        email = get("email").lower()
        amount, date = parse_amount(get("amount")), parse_date(get("order_date"))
        if not get("customer"):
            rejected.append((label, "missing customer")); continue
        if not EMAIL_RE.match(email):
            rejected.append((label, "invalid email")); continue
        if amount is None:
            rejected.append((label, "invalid amount")); continue
        if date is None:
            rejected.append((label, "invalid date")); continue
        clean.append({
            "order_id": oid,
            "customer": " ".join(get("customer").split()),
            "email": email,
            "order_date": date,
            "amount_usd": f"{amount:.2f}",
            "status": get("status").lower(),
        })

    fields = ["order_id", "customer", "email", "order_date", "amount_usd", "status"]
    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(clean)

    paid = sum(float(r["amount_usd"]) for r in clean if r["status"] == "paid")
    lines = [
        "# Orders cleaning report", "",
        f"- Input rows: {len(rows)}",
        f"- Clean rows: {len(clean)}",
        f"- Rejected rows: {len(rejected)}",
        f"- Paid total (clean rows only): ${paid:,.2f}", "",
        "## Rejected rows", "",
    ]
    lines += [f"- {a}: {b}" for a, b in rejected] or ["- (none)"]
    lines += ["", "Rejected rows were excluded, not repaired. "
              "Fix them in the source file and re-run if they should be included."]
    Path(report).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"input={len(rows)} clean={len(clean)} rejected={len(rejected)} paid_total=${paid:,.2f}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
