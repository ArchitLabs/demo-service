# demo-service

A tiny order-pricing service in Python, the running example of a playlist.

## Commands
- Test: `python -m pytest -q`. Run it after every change.

## Conventions
- Bad input raises ValueError with a short message, the way quote() rejects
  a bad quantity. Add no new exception classes.
- Change only the files the request needs, and add one test for it to the
  test file of the module you change: test_catalog.py for catalog.py,
  test_quotes.py for quotes.py, test_shipping.py for shipping.py,
  test_coupons.py for coupons.py, test_orders.py for anything else.
- Never change the expected values in an existing test.
- prices.py, soak.py and the episode scripts (first_session.py, compare_prompts.py,
  before_after.py, review.py, export_orders.py) run the playlist's demos, not the service: leave them alone.
- Leave git to me: don't commit, push or open pull requests.

## Design system
- Colors: primary #0f766e, pass #15803d, fail #b91c1c, surface #f8fafc
- Typography: Inter for body, JetBrains Mono for code
- Spacing: 8px scale, 6px border radius

## Report pages
- A report page shows the code and the test results only: no git history, no
  author names, no email addresses.
