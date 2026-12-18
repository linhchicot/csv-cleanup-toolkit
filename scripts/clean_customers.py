#!/usr/bin/env python3
"""Clean a messy customers CSV and write a report.

Usage:
    python3 clean_customers.py input.csv output_clean.csv report.md

Expected columns (aliases accepted, case/space-insensitive):
    customer_id | full_name | phone | city | signup_date | plan
Aliases: id, name, mobile/telephone, town, date/joined, tier.

Rules: dedupe by customer_id (first wins), trim + title-case name/city,
strip phone separators (keeps leading +), normalise signup date to ISO,
title-case plan. Missing phone is kept blank and flagged in the report —
never invented. Rows missing id/name or with an invalid date are rejected
with a reason. Pure Python 3.10+ standard library.
"""
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

ALIASES = {
    "customer_id": ("customer_id", "id", "customer_no"),
    "full_name": ("full_name", "name", "customer", "customer_name"),
    "phone": ("phone", "mobile", "telephone", "phone_number"),
    "city": ("city", "town"),
    "signup_date": ("signup_date", "date", "joined", "created_at"),
    "plan": ("plan", "tier", "package"),
}
DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y")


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


def clean_phone(v):
    v = v.strip()
    if not v:
        return ""
    digits = re.sub(r"\D", "", v)
    return ("+" if v.startswith("+") else "") + digits


def title(v):
    return " ".join(v.split()).title()


def main(inp, outp, report):
    with open(inp, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = map_columns(reader.fieldnames)
        rows = list(reader)

    seen, clean, rejected, warnings = set(), [], [], []
    for i, r in enumerate(rows, start=2):
        get = lambda c: (r.get(cols[c]) or "").strip()
        cid = get("customer_id")
        label = cid or f"line {i}"
        if not cid:
            rejected.append((label, "missing customer_id")); continue
        if cid in seen:
            rejected.append((label, "duplicate customer_id")); continue
        seen.add(cid)
        if not get("full_name"):
            rejected.append((label, "missing full_name")); continue
        date = parse_date(get("signup_date"))
        if date is None:
            rejected.append((label, "invalid signup_date")); continue
        phone = clean_phone(get("phone"))
        if not phone:
            warnings.append((label, "missing phone (kept blank)"))
        clean.append({
            "customer_id": cid,
            "full_name": title(get("full_name")),
            "phone": phone,
            "city": title(get("city")),
            "signup_date": date,
            "plan": title(get("plan")),
        })

    fields = ["customer_id", "full_name", "phone", "city", "signup_date", "plan"]
    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(clean)

    lines = [
        "# Customers cleaning report", "",
        f"- Input rows: {len(rows)}",
        f"- Clean rows: {len(clean)}",
        f"- Rejected rows: {len(rejected)}",
        f"- Warnings: {len(warnings)}", "",
        "## Rejected rows", "",
    ]
    lines += [f"- {a}: {b}" for a, b in rejected] or ["- (none)"]
    lines += ["", "## Warnings (row kept)", ""]
    lines += [f"- {a}: {b}" for a, b in warnings] or ["- (none)"]
    lines += ["", "Missing values were flagged, never invented."]
    Path(report).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"input={len(rows)} clean={len(clean)} rejected={len(rejected)} warnings={len(warnings)}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
