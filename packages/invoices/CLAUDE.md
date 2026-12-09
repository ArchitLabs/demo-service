# invoices

The invoices package: invoice totals, used by the notify package.

- Amounts are whole paise in an int (₹1 is 100 paise). Never use float for money.
- A percentage of an amount follows @docs/rounding.md.
- Tests for this package go in test_invoices.py, in this folder. Run them from here: `python -m pytest -q`.
