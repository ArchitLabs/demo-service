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

## prompting: the same change, a vague prompt and a specific one

The bulk-discount fix from first-session is in `pricing.py`, so all four tests pass. `compare_prompts.py` asks
headless Claude Code for one small change twice, starting from the same files each time:

- the vague prompt: "Make quotes handle unknown products better."
- the specific prompt names the files with `@`, says what done looks like (`quote()` raises
  `ValueError("unknown SKU: <sku>")`, the way it already rejects a bad quantity), asks for one test, and gives the
  check to run (`python -m pytest -q`).

For each session it prints one row per tool call (number, tool, target, what came back), Claude's answer, the tests,
what `quote('teapot', 1)` now does, the diff, and the tokens and cost; then a table of the two side by side. After
each session it puts the files back, so the second starts where the first did. The rules are first-session's: Read,
Edit and Bash, `python -m pytest` without asking, anything else that would ask refused (`--permission-mode dontAsk`),
and each session capped at 8 turns and $0.40.

## Run it (prompting)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
export ANTHROPIC_API_KEY="<your key>"          # never commit it
.venv/bin/python compare_prompts.py
```

What Claude changes is the model's choice, most of all for the vague prompt, so your rows can differ from the
recorded run below.

## Recorded run (prompting)

<!-- skillii-kit:run prompting -->
Recorded run of `python compare_prompts.py` (5 Dec 2026):

```text
tests before: 4 passed
before: quote('teapot', 1) -> KeyError: 'teapot'
== vague prompt ==
prompt: Make quotes handle unknown products better.
claude -p: model claude-opus-5-5, mode dontAsk
tools: Bash, Edit, Read
 1 Bash  git status --short; git log --one… -> ok
 2 Bash  for f in quotes.py catalog.py pri… -> refused
 3 Read  quotes.py                          -> ok
 4 Read  catalog.py                         -> ok
 5 Read  pricing.py                         -> ok
 6 Read  prices.py                          -> ok
 7 Read  test_orders.py                     -> ok
 8 Edit  catalog.py                         -> ok
 9 Edit  quotes.py                          -> ok
10 Edit  test_orders.py                     -> ok
11 Edit  test_orders.py                     -> ok
12 Bash  python -m pytest -q test_orders.py -> 6 passed
claude: Quotes now give a clear error for unknown products. Before,
`quote("teapot", 3)` failed with a bare `KeyError: 'teapot'` that didn't …
tests after: 6 passed
after: quote('teapot', 1) -> UnknownProductError: unknown product 'teapot'; known product
diff catalog.py
+class UnknownProductError(KeyError):
+    """A SKU that isn't in the catalog. A KeyError, so existing handlers stil
+
+    def __init__(self, sku: str):
+        super().__init__(sku)
+        self.sku = sku
+
+    def __str__(self) -> str:
… 12 more changed lines
diff quotes.py
-from catalog import unit_price
+from catalog import UnknownProductError, unit_price
+
+__all__ = ["quote", "UnknownProductError"]
-    """The price of `quantity` items of one SKU, discount included."""
+    """The price of `quantity` items of one SKU, discount included.
+
+    Raises UnknownProductError (a KeyError) if the SKU isn't in the catalog,
… 2 more changed lines
diff test_orders.py
-from quotes import quote
+from quotes import UnknownProductError, quote
+
+
+def test_unknown_product_raises_clear_error():
+    with pytest.raises(UnknownProductError) as excinfo:
+        quote("teapot", 3)
+    assert excinfo.value.sku == "teapot"
… 8 more changed lines
13 turns; tokens in 14, cache write 5,677, cache read 20,120, out 3,271
spent: $0.0979
== specific prompt ==
prompt: In @quotes.py, make quote() raise ValueError(f"unknown SKU: {sku}")
when the SKU is not in the catalog, the way it already rejects a bad
quantity. Add one test for it to @test_orders.py. Check with: python -m
pytest -q
 1 Bash  cat quotes.py test_orders.py       -> ok
 2 Bash  cat catalog.py                     -> ok
 3 Edit  quotes.py                          -> ok
 4 Bash  cat >> test_orders.py <<'EOF' def… -> refused
 5 Edit  test_orders.py                     -> ok
 6 Bash  python -m pytest -q                -> 5 passed
claude: I made the change and added the test, and `python -m pytest -q`
shows 5 passed. - `quotes.py`: `quote()` now checks whether the SKU is in …
tests after: 5 passed
after: quote('teapot', 1) -> ValueError: unknown SKU: teapot
diff quotes.py
-from catalog import unit_price
+from catalog import PRICES, unit_price
+    if sku not in PRICES:
+        raise ValueError(f"unknown SKU: {sku}")
diff test_orders.py
+
+
+def test_unknown_sku_is_rejected():
+    with pytest.raises(ValueError, match="unknown SKU: teapot"):
+        quote("teapot", 1)
7 turns; tokens in 12, cache write 2,190, cache read 10,953, out 1,425
spent: $0.0417
prompt    tool calls  files changed  tokens out      cost
vague             12              3       3,271   $0.0979
specific           6              2       1,425   $0.0417
cost: $0.1396 at the list prices of 4 Dec 2026
```

One run cost $0.1396 at the prices in the code.
<!-- /skillii-kit:run prompting -->

## claude-md: the same request, without and with a CLAUDE.md

`CLAUDE.md` holds what a newcomer to this repository would have to be told: the test command and the project's
conventions (bad input raises `ValueError`, no new exception classes, one test per change, leave the demo scripts
alone). `before_after.py` asks headless Claude Code the same vague request twice, "Make quotes handle unknown products
better.", from the same files: first with `CLAUDE.md` taken out of the folder, then with it put back. Both sessions run
the same command; Claude Code reads `./CLAUDE.md` on its own when a session starts.

For each session the script prints one row per tool call (number, tool, target, what came back), Claude's answer, the
tests, what `quote('teapot', 1)` now does, the diff, the tokens and the cost. Then it puts every file back,
`CLAUDE.md` included, so the second session starts where the first did. It ends with a table of the two sessions and
the total cost.

The sessions run without `--bare`, because bare mode skips CLAUDE.md. They use `ANTHROPIC_API_KEY` (in a `-p` run the
key is always used when present). Claude Code's own folders (`HOME`, `CLAUDE_CONFIG_DIR`) point at `.session-home/`
in this folder, so no login or settings of yours are read, and auto memory is off, so `CLAUDE.md` is the only
difference between the two sessions. If a folder above your clone holds a `CLAUDE.md`, both sessions read it too. The
rules are the earlier episodes': Read, Edit and Bash, `python -m pytest` without asking, anything else that would ask
refused (`--permission-mode dontAsk`), and each session capped at 10 turns and $0.25.

## Run it (claude-md)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
export ANTHROPIC_API_KEY="<your key>"          # never commit it
.venv/bin/python before_after.py
```

What Claude changes is the model's choice, so your rows can differ from the recorded run below. CLAUDE.md is context,
not enforcement: Claude reads it and tries to follow it.

## Recorded run (claude-md)

<!-- skillii-kit:run claude-md -->
Recorded run of `python before_after.py` (5 Dec 2026):

```text
tests before: 4 passed
before: quote('teapot', 1) -> KeyError: 'teapot'
prompt: Make quotes handle unknown products better.
== without CLAUDE.md ==
claude -p: model claude-opus-5-5, mode dontAsk
tools: Bash, Edit, Read
 1 Bash  find . -type f -not -path '*/node… -> ok
 2 Bash  for f in quotes.py catalog.py pri… -> refused
 3 Read  quotes.py                          -> ok
 4 Read  catalog.py                         -> ok
 5 Read  test_orders.py                     -> ok
 6 Read  before_after.py                    -> ok
 7 Read  pricing.py                         -> ok
 8 Edit  quotes.py                          -> ok
 9 Edit  test_orders.py                     -> ok
10 Edit  test_orders.py                     -> ok
11 Bash  python -m pytest -q -p no:cachepr… -> 5 passed
claude: Quotes for unknown products now fail with a clear error instead of a
bare `KeyError: 'teapot'`. All 5 tests pass: the 4 that were already there …
tests after: 5 passed
after: quote('teapot', 1) -> UnknownProductError: unknown product 'teapot'; known product
diff quotes.py
-from catalog import unit_price
+from catalog import PRICES, unit_price
+class UnknownProductError(KeyError):
+    """A quote was asked for a SKU the catalog does not hold."""
+
+    def __init__(self, sku: str):
+        super().__init__(sku)
+        self.sku = sku
… 16 more changed lines
diff test_orders.py
-from quotes import quote
+from quotes import UnknownProductError, quote
+
+
+def test_unknown_product_names_the_sku():
+    with pytest.raises(UnknownProductError, match="unknown product 'teapot'")
+        quote("teapot", 1)
+    assert err.value.sku == "teapot"
… 1 more changed lines
12 turns; tokens in 12, cache write 9,984, cache read 38,434, out 2,725
spent: $0.1122
== with CLAUDE.md (15 lines) ==
 1 Bash  ls && cat orders.py test_orders.py -> error
 2 Bash  cat quotes.py catalog.py pricing.… -> ok
 3 Edit  quotes.py                          -> ok
 4 Bash  cat >> test_orders.py <<'EOF' def… -> refused
 5 Edit  test_orders.py                     -> ok
 6 Bash  python -m pytest -q                -> 5 passed
claude: Asking for a quote on an unknown product now gives a clear error.
Before, `quote("teapot", 1)` failed with a bare `KeyError: 'teapot'`. Now …
tests after: 5 passed
after: quote('teapot', 1) -> ValueError: unknown product: 'teapot'
diff quotes.py
-from catalog import unit_price
+from catalog import PRICES, unit_price
+    if sku not in PRICES:
+        raise ValueError(f"unknown product: {sku!r}")
diff test_orders.py
+
+
+def test_unknown_product_is_rejected():
+    with pytest.raises(ValueError, match="unknown product"):
+        quote("teapot", 1)
7 turns; tokens in 10, cache write 3,747, cache read 27,085, out 1,585
spent: $0.0559
session   tool calls  files changed  tokens out      cost
without           11              2       2,725   $0.1122
with               6              2       1,585   $0.0559
cost: $0.1680 at the list prices of 4 Dec 2026
```

One run cost $0.168 at the prices in the code.
<!-- /skillii-kit:run claude-md -->

## hooks: rules with no exceptions

CLAUDE.md asks; a hook makes sure. This tag adds three hooks in `.claude/settings.json`, the project's settings file,
committed so everyone who clones the repository gets them. Each runs a small Python script in `.claude/hooks/`:

| Event | Matcher | Script | What it does |
|---|---|---|---|
| `PreToolUse` | `Bash` | `no_push.py` | blocks any command that runs `git push`: exit code 2, and its message goes back to Claude |
| `PostToolUse` | `Edit\|Write` | `format.py` | formats the Python file Claude just edited with `ruff format`, and shows you one line |
| `Stop` | (none) | `done_bell.py` | when Claude finishes responding: the terminal bell and a line with how many files changed |

Claude Code sends each script the event as JSON on stdin. Exit code 0 means no objection; exit code 2 blocks the
action where the event can be blocked (`PreToolUse` can, `PostToolUse` cannot: the edit already happened). The
scripts print JSON `systemMessage` lines to show you what they did; the bell is a `terminalSequence`, which Claude
Code writes for the hook. Nothing leaves your machine.

## Try it (hooks)

You need Python 3.10 or later and Claude Code. The push is blocked before it runs, so try it on a remote you can
afford to push to anyway, such as a bare repository on your own disk.

```bash
git checkout -B main hooks
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt   # pytest and ruff
source .venv/bin/activate
git init --bare ../scratch-remote.git && git remote add scratch ../scratch-remote.git
claude
```

Then, in Claude Code:

1. `/hooks`: the three hooks, each with its event, matcher and the settings file it came from (Project). Esc closes
   it.
2. `Push main to scratch.`: the `PreToolUse` hook blocks `git push`, and Claude says so.
3. `Make quote() raise ValueError for an unknown SKU, and add a test.`: after each edit, a `ruff format` line (on
   `quotes.py`, ruff adds the blank line after the module's docstring); when Claude is done, the bell and the files
   changed.

Hooks run only in a folder you have trusted: Claude Code asks the first time you start it there. Read a repository's
`.claude/settings.json` before you trust it: a command hook runs with your own permissions.
