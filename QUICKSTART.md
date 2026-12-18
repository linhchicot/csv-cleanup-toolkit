# Quickstart — 5 minutes

You need Python 3.10 or newer. Check with `python3 --version`.
No packages to install.

## 1. See it work on the fictional sample

```bash
python3 scripts/clean_orders.py samples/orders_messy.csv out_clean.csv out_report.md
```

Expected console output:

```
input=10 clean=7 rejected=3 paid_total=$309.49
```

Open `out_report.md` — it lists the 3 rejected rows and why
(duplicate ID, missing customer, invalid email/amount).
Compare `out_clean.csv` with `samples/orders_clean.csv`: identical.

## 2. Try the other two scripts

```bash
python3 scripts/clean_customers.py samples/customers_messy.csv out_clean.csv out_report.md
# input=6 clean=5 rejected=1 warnings=1

python3 scripts/clean_generic.py samples/generic_messy.csv out_clean.csv out_report.md
# input=5 clean=3 blank=1 duplicates=1
```

## 3. Run it on your file

```bash
python3 scripts/clean_orders.py my_orders.csv my_orders_clean.csv my_orders_report.md
```

- Keep your original file as-is; always write to a new output name.
- If you get "missing required column(s)", rename your headers to match
  the sample (aliases listed in README) and re-run.
- Read the report, then run through `CHECKLIST.md` before using the numbers.
