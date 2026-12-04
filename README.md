# demo-service

A tiny order-pricing service in Python, the running example of the SKILLii playlist "Claude Code: Zero to Daily Pro".
Each episode's state of the code is a tag.

## first-session: a first Claude Code session on a real bug

`pricing.py` has one planted bug: the comment says orders of 10 items or more get the bulk discount, and one of the
four tests in `test_orders.py` fails. `first_session.py` runs one headless Claude Code session (`claude -p`) that finds
and fixes it, and prints one row per step: the tool, its target and what came back. Around the session it prints the
tests before and after, the diff of what changed, and what the session cost. If the session ends without a result, it
prints one row saying why (its error, or the wrapper's) and the exit code.

The session's rules stand in for the permission prompts you would answer in an interactive session: Claude Code has
the Read, Edit and Bash tools, may read, edit and run `python -m pytest` without asking, and any other call that would
ask is refused (`--permission-mode dontAsk`). The run is capped at 10 turns and $0.50 (`--max-budget-usd`).

## Run it

You need Python 3.10 or later, Claude Code, and an Anthropic API key: the session runs with `--bare`, which uses
`ANTHROPIC_API_KEY` and never your subscription login.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q                 # see the failing test yourself
export ANTHROPIC_API_KEY="<your key>"          # never commit it
.venv/bin/python first_session.py
```

`first_session.py` calls Claude Code at `/opt/homebrew/bin/claude`; change `CLAUDE` if yours is elsewhere. Claude's
fix is the model's choice, so your rows can differ from the recorded run below. Check the diff before you keep the
change, then `git checkout -- pricing.py` to start again.

## Recorded run

<!-- skillii-kit:run first-session -->
Recorded run of `python first_session.py` (5 Dec 2026):

```text
tests before: 1 failed, 3 passed
  failing: test_bulk_discount_starts_at_ten_items
prompt: The tests fail. Find the bug and fix the code, not the tests. Check
your fix with: python -m pytest -q
claude -p: model claude-opus-5-5, mode dontAsk
tools: Bash, Edit, Read
allowed without asking: Read, Edit, Bash(python -m pytest *)
 1 Bash  ls -R | grep -v pyc | head -50; p… -> ok
 2 Bash  cat quotes.py pricing.py prices.p… -> ok
 3 Edit  pricing.py                         -> ok
 4 Bash  python -m pytest -q 2>&1 | tail -3 -> 4 passed
claude: I fixed the bug and all 4 tests now pass (`python -m pytest -q`).
The bug: an off-by-one in `pricing.py`. The comment on `BULK_MIN_ITEMS = …
tests after: 4 passed
diff pricing.py
-    if quantity > BULK_MIN_ITEMS:
+    if quantity >= BULK_MIN_ITEMS:
5 turns; tokens in 10, cache write 2,081, cache read 8,327, out 678
cost: $0.0257 at the list prices of 4 Dec 2026
```

One run cost $0.0257 at the prices in the code.
<!-- /skillii-kit:run first-session -->
