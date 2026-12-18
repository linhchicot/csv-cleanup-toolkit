#!/usr/bin/env python3
"""Smoke tests: python3 tests/test_toolkit.py (from toolkit root)."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []


def run(script, inp, expect_ok=True):
    with tempfile.TemporaryDirectory() as d:
        out, rep = Path(d) / "out.csv", Path(d) / "rep.md"
        p = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / script), str(inp), str(out), str(rep)],
            capture_output=True, text=True)
        if expect_ok and p.returncode != 0:
            failures.append(f"{script} failed: {p.stderr.strip()}")
            return "", "", ""
        if not expect_ok:
            return p.stdout, p.stderr, str(p.returncode)
        return p.stdout.strip(), out.read_text(), rep.read_text()


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" — {detail}"))
    if not cond:
        failures.append(name)


# 1. Orders sample reproduces shipped clean file + known totals
stdout, out, rep = run("clean_orders.py", ROOT / "samples/orders_messy.csv")
check("orders stdout", stdout == "input=10 clean=7 rejected=3 paid_total=$309.49", stdout)
check("orders clean matches sample",
      out == (ROOT / "samples/orders_clean.csv").read_text())
check("orders report lists reasons",
      "duplicate order_id" in rep and "missing customer" in rep)

# 2. Customers sample
stdout, out, rep = run("clean_customers.py", ROOT / "samples/customers_messy.csv")
check("customers stdout", stdout == "input=6 clean=5 rejected=1 warnings=1", stdout)
check("customers clean matches sample",
      out == (ROOT / "samples/customers_clean.csv").read_text())
check("customers missing phone flagged, kept blank",
      "missing phone" in rep and "C04,Dina Haddad,,Springfield" in out)

# 3. Generic sample
stdout, out, rep = run("clean_generic.py", ROOT / "samples/generic_messy.csv")
check("generic stdout", stdout == "input=5 clean=3 blank=1 duplicates=1", stdout)
check("generic headers normalised", out.startswith("product,qty,note"))

# 4. Column aliases + messy headers accepted
with tempfile.TemporaryDirectory() as d:
    f = Path(d) / "alias.csv"
    f.write_text("Order No,Name,Mail,Date,Total,State\n"
                 "B1,  Jo Lee ,JO@EXAMPLE.COM,2026-01-05,$10,PAID\n")
    stdout, out, _ = run("clean_orders.py", f)
    check("aliases accepted", stdout.startswith("input=1 clean=1"), stdout)
    check("alias row normalised", "B1,Jo Lee,jo@example.com,2026-01-05,10.00,paid" in out, out)

# 5. Missing column -> clear error, no guessing
with tempfile.TemporaryDirectory() as d:
    f = Path(d) / "bad.csv"
    f.write_text("order_id,customer\nB1,Jo\n")
    _, stderr, code = run("clean_orders.py", f, expect_ok=False)
    check("missing column errors clearly",
          code != "0" and "missing required column" in stderr, stderr)

print("\n" + ("ALL TESTS PASSED" if not failures else f"{len(failures)} FAILURE(S)"))
sys.exit(1 if failures else 0)
