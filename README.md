# CSV Cleanup Toolkit

Small, dependency-free Python scripts that turn messy order and customer
CSVs into clean files — and, more importantly, **tell you exactly what
they threw away and why**.

Duplicate rows, emails in ALL CAPS, dates in three formats, amounts like
`$1,299.00`, missing names: cleaning that by hand eats an hour and still
misses things. These scripts do the boring part and write a Markdown
report listing every rejected row with its reason.

## Scripts

- `scripts/clean_orders.py` — deduplicates by order ID, validates emails
  and amounts, normalises dates to ISO format, and reports the paid total
  of the clean rows only.
- `scripts/clean_customers.py` — deduplicates by customer ID, trims and
  title-cases names/cities, strips phone separators, standardises plan
  names. Missing phone numbers are flagged, never invented.
- `scripts/clean_generic.py` — for any other CSV: trims whitespace,
  normalises headers to snake_case, drops blank and fully-duplicate rows.

**No dependencies.** Pure Python 3.10+ standard library. Nothing to
install, no accounts, your data never leaves your machine.

## Quick start

All sample data is **fictional** (`example.com` emails, `555` phone
numbers) and labelled as such.

```bash
python3 scripts/clean_orders.py samples/orders_messy.csv out_clean.csv out_report.md
# input=10 clean=7 rejected=3 paid_total=$309.49

python3 scripts/clean_customers.py samples/customers_messy.csv out_clean.csv out_report.md
# input=6 clean=5 rejected=1 warnings=1

python3 scripts/clean_generic.py samples/generic_messy.csv out_clean.csv out_report.md
# input=5 clean=3 blank=1 duplicates=1
```

Compare your output with `samples/*_clean.csv` and `samples/*_report.md` —
they are the exact outputs the scripts produce on the samples.
See `QUICKSTART.md` for a 5-minute walkthrough and `CHECKLIST.md` before
trusting cleaned numbers.

## Using your own file

```bash
python3 scripts/clean_orders.py my_orders.csv my_orders_clean.csv my_orders_report.md
```

Always keep your original file untouched and write to a new output file.
Read the report before trusting the numbers.

## Renaming columns

The scripts expect the column names shown in the samples, but common
aliases are accepted automatically (case/space-insensitive):

| Script | Canonical columns | Accepted aliases |
|---|---|---|
| clean_orders | order_id, customer, email, order_date, amount, status | id/order_no, name/customer_name, mail, date, total/price, state |
| clean_customers | customer_id, full_name, phone, city, signup_date, plan | id, name, mobile/telephone, town, date/joined, tier |

If a required column is missing, the script stops with a clear error
listing what it found — it never guesses which column is which. Rename
the header in your file (or add the alias to the `ALIASES` table at the
top of the script) and re-run.

## Date formats

Accepted: `2026-12-01`, `2026/12/01`, `01-12-2026`, `01/12/2026`
(day-first), `12/01/2026` (month-first, only tried after day-first).
Ambiguous dates like `03/04/2026` are read day-first. If your source is
month-first US format throughout, remove `"%d/%m/%Y"` from
`DATE_FORMATS` at the top of the script.

## Honest limits

- They clean and report; they do not guess missing data, merge fuzzy
  duplicates (e.g. "Jon Smith" vs "John Smith"), or replace a database.
- Deduplication keeps the first occurrence of an ID and rejects later ones.
- Amounts are treated as plain numbers after stripping currency symbols
  and thousands separators; multi-currency files need separate handling.

## Tests

```bash
python3 tests/test_toolkit.py
```

## Contributing

Issues and pull requests are welcome. Please keep the zero-dependency
rule, never make the scripts guess missing data, and add a test for any
new cleaning rule. Sample data must stay fictional.

## Support

If this saved you an hour of spreadsheet pain, you can sponsor
development via the **Sponsor** button on GitHub (see
`.github/FUNDING.yml`).

## License

MIT — see `LICENSE`. AI-assisted drafting, human-reviewed.

---
More tools & bundles by Lính Chí Cốt: https://chicotlinh.gumroad.com/ · SiteWatch pilot: https://chicotlinh.gumroad.com/l/tntxy

---

🐱 **Cat Dev** by Lính Chí Cốt · [Store](https://chicotlinh.gumroad.com/) · [GitHub](https://github.com/linhchicot)
