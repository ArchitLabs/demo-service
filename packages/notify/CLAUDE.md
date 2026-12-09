# notify

The notify package: the text messages sent to customers.

- A message is plain text, at most 160 characters (one SMS).
- Show money with format_rupees(); never build a ₹ string by hand.
- Tests for this package go in test_notify.py, in this folder. Run them from here: `python -m pytest -q`.
