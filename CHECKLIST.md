# Checklist — before you trust cleaned numbers

Run through this after every cleaning job, before reporting totals or
importing the file anywhere.

## Counts
- [ ] Input rows = clean rows + rejected rows (check the report header).
- [ ] Rejected count is plausible — a sudden spike usually means a
      changed export format, not suddenly worse data.
- [ ] Duplicate IDs in the report: confirm they really are duplicates,
      not two different orders reusing an ID.

## Rejected rows
- [ ] Read every rejection reason. Fix fixable rows in the **source**
      file and re-run; never hand-edit the clean output to sneak them in.
- [ ] Missing customer/name rows: decide whether they are test rows,
      deleted accounts, or a broken export.

## Money
- [ ] Paid total in the report counts clean `paid` rows only — confirm
      that matches how you define revenue (refunds? shipped?).
- [ ] Spot-check 3 amounts against the source, especially ones that had
      currency symbols or thousands separators.
- [ ] Multi-currency file? Stop — amounts were treated as one currency.

## Dates
- [ ] Spot-check ambiguous dates (e.g. `03/04/2026`): the scripts read
      day-first. If your source is month-first, adjust `DATE_FORMATS`
      (see README) and re-run.
- [ ] No clean row has a date in the future or absurdly in the past.

## Customers
- [ ] Warnings list: missing phones are blank on purpose — fill them
      from your CRM, do not guess.
- [ ] Title-casing can mangle names like "McDonald" or "van der Berg";
      spot-check names you recognise.

## Hygiene
- [ ] Original file kept untouched, output written to a new filename.
- [ ] Report saved next to the clean file so the next person can audit it.
