#!/usr/bin/env python3
"""Clean any CSV: trim whitespace, normalise headers, drop blank and
fully-duplicate rows. Values are otherwise left exactly as-is.

Usage:
    python3 clean_generic.py input.csv output_clean.csv report.md

Headers become lowercase snake_case (" Order ID " -> "order_id").
Duplicate detection compares the full trimmed row. Nothing is guessed
or filled in. Pure Python 3.10+ standard library.
"""
import csv
import re
import sys
from pathlib import Path


def norm_header(h, index):
    name = re.sub(r"[^a-z0-9]+", "_", (h or "").strip().lower()).strip("_")
    return name or f"column_{index + 1}"


def main(inp, outp, report):
    with open(inp, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    if not rows:
        raise SystemExit("ERROR: input file is empty (no header row).")

    headers, seen_headers = [], {}
    for i, h in enumerate(rows[0]):
        name = norm_header(h, i)
        if name in seen_headers:  # keep both, disambiguate
            seen_headers[name] += 1
            name = f"{name}_{seen_headers[name]}"
        else:
            seen_headers[name] = 1
        headers.append(name)

    width = len(headers)
    seen, clean, blank, dupes = set(), [], 0, 0
    for raw in rows[1:]:
        cells = [c.strip() for c in (raw + [""] * width)[:width]]
        if not any(cells):
            blank += 1
            continue
        key = tuple(cells)
        if key in seen:
            dupes += 1
            continue
        seen.add(key)
        clean.append(cells)

    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(clean)

    total = len(rows) - 1
    Path(report).write_text(
        "# Generic cleaning report\n\n"
        f"- Input rows: {total}\n"
        f"- Clean rows: {len(clean)}\n"
        f"- Blank rows dropped: {blank}\n"
        f"- Fully-duplicate rows dropped: {dupes}\n"
        f"- Headers: {', '.join(headers)}\n\n"
        "Values were trimmed only; nothing was guessed or filled in.\n",
        encoding="utf-8",
    )
    print(f"input={total} clean={len(clean)} blank={blank} duplicates={dupes}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
