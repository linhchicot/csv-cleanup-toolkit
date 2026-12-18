# Orders cleaning report

- Input rows: 10
- Clean rows: 7
- Rejected rows: 3
- Paid total (clean rows only): $309.49

## Rejected rows

- A1002: duplicate order_id
- A1004: missing customer
- A1005: invalid email

Rejected rows were excluded, not repaired. Fix them in the source file and re-run if they should be included.
