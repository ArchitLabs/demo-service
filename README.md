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

## plan-mode: see the plan, and change it, before Claude edits

`receipt.py` prints what a customer sees for an order: the items, the bulk discount when it applies, and the total.
So a change to how an order is priced now has three places to land: `pricing.py`, `quotes.py` and `receipt.py`, and
the tests in `test_orders.py`. That is the kind of change worth planning before any file is touched.

In plan mode Claude Code reads the code and writes a plan, and edits nothing until you approve it. At the approval
prompt you can approve, or choose "No, keep planning" and tell Claude what to change.

## Run it (plan-mode)

This one is an interactive session, on your own Claude Code login.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q                 # 5 passed: the starting point
claude
```

In Claude Code, press `Shift+Tab` until the status bar shows `⏸ plan mode on`, then ask:

```text
Add a promo code, SAVE5, that takes $5 off an order.
```

Read the plan before you answer. If it is not what you want, choose "No, keep planning" and say what to change; when
it is, approve it and let Claude make the change. Then `git diff --stat` shows what it touched, and
`git checkout -- . && git clean -fd` puts the folder back.

## sessions: get a conversation back, name it, branch it

A Claude Code session is a saved conversation tied to this folder, so work can stop and start again. Here is a change
done in two sittings. First ask, and change nothing:

```text
If the bulk discount started at 5 items instead of 10, what would change? Don't edit anything yet.
```

Name the session with `/rename bulk-at-five`, then `/exit`. Later, in the same folder, `claude --continue` brings the
whole conversation back, so the next prompt can be as short as:

```text
Go ahead and make that change.
```

## Run it (sessions)

This one is an interactive session, on your own Claude Code login.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q                 # 5 passed: the starting point
claude
```

Then, in Claude Code: the first prompt above, `/rename bulk-at-five`, `/exit`; `claude --continue` and the second
prompt; `/btw` for a side question; `/branch try-15-percent` to try another idea without losing this one; `/resume` to
go back; `/recap` and `/export`. `claude --resume` from the shell opens the session picker, and
`git checkout -- . && git clean -fd` puts the folder back.

## commands: the slash commands worth knowing

Type `/` in Claude Code and a menu lists the commands you can run; type a few letters after it to filter the list.
Two kinds are mixed in that menu. Built-in commands run fixed logic in Claude Code itself: `/usage`, `/stats`,
`/config` and `/powerup` are four of them. Bundled skills are a prompt handed to Claude, so they count against your
plan like any other request: `/simplify`, `/insights`, `/batch` and `/fewer-permission-prompts` are four of those.

`cart.patch` is a change to try `/simplify` on. It adds `cart_quote()` to `quotes.py`, the price of a cart of several
SKUs, and one test for it. It works and the tests pass, but it repeats what `quote()` and the bulk discount in
`pricing.py` already do.

## Run it (commands)

This one is an interactive session, on your own Claude Code login.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
git apply cart.patch
.venv/bin/python -m pytest -q                 # 6 passed: the change works
claude
```

Then, in Claude Code: `/` to see the commands; `/powerup` for the lessons; `/simplify` to clean up the change and
`! git diff` to see what it did; then `/usage`, `/stats` and `/config`. `git checkout -- . && git clean -fd` puts the
folder back.

## permissions: modes, auto mode and rules

`.claude/settings.json` holds this project's permission rules, shared with everyone who clones it:

- an **allow** rule, `Bash(python -m pytest *)`: Claude Code runs the tests without asking;
- a **deny** rule, `Bash(git push *)`: Claude Code refuses any command that starts with `git push`, in every
  permission mode, auto mode included.

Rules are checked deny first, then ask, then allow. A rule matches the command as it is written, so it is not a
security boundary around a program; for that, use the sandbox. Run `/permissions` in Claude Code to see each rule and
the file it comes from.

## Run it (permissions)

This one is an interactive session, on your own Claude Code login.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
git apply cart.patch                          # a change to commit
claude --permission-mode default              # Manual mode: Claude Code asks before it acts
```

Then, in Claude Code: ask it to run the tests, commit the change and push it. The tests run without a question (the
allow rule), the commit asks you first, and the push is refused (the deny rule). `/permissions` lists the rules;
Shift+Tab cycles the modes. `git checkout -- . && git clean -fd` puts the folder back (and `git reset --hard
permissions` drops the commit).

## sandbox: lock down files and network

Claude Code's sandbox puts an operating-system boundary around the shell commands Claude runs: Seatbelt on macOS,
bubblewrap on Linux and WSL2. It is off until you turn it on with `/sandbox`. Inside it, a command can write only to
the project folder and a temporary folder, and it reaches the network only through a proxy that checks each host.

`sandbox.patch` is the fix for what the sandbox breaks here. It adds a `sandbox` block to `.claude/settings.json`:

- `filesystem.allowWrite`, `/tmp/demo-service-reports`: commands may write a test report there;
- `network.allowedDomains`, `example.com`: commands may reach that one host.

`.gitignore` lists `.claude/settings.local.json`, the file `/sandbox` saves your choice to.

## Run it (sandbox)

This one is an interactive session, on your own Claude Code login, on macOS, Linux or WSL2.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
mkdir -p /tmp/demo-service-reports            # the folder the fix allows (on Linux it must exist)
claude --permission-mode default              # Manual mode
```

Then, in Claude Code: `/sandbox`, and choose "Sandbox commands, with auto-allow". Ask Claude to run
`python -m pytest -q > /tmp/demo-service-reports/report.txt; curl -sS -o /dev/null -w '%{http_code}\n' https://example.com`:
the write fails with "Operation not permitted" and Claude Code asks about example.com (answer No). Then
`! git apply sandbox.patch`, check `/sandbox` (its Config tab lists the new path and host) and ask for the same command
again: the report is written and example.com answers. `git checkout -- . && git clean -fdx` puts the folder back
(it also removes `.claude/settings.local.json`, so the sandbox is off again), and `rm -r /tmp/demo-service-reports`.

## settings: scopes and precedence

Claude Code reads its settings from several JSON files. Each file has a scope, the people and projects it applies to:

- `~/.claude/settings.json`, **user**: yours, in every project on this machine;
- `.claude/settings.json`, **shared project**: this project's, committed, so everyone who clones it gets it;
- `.claude/settings.local.json`, **project local**: yours, in this project only. `.gitignore` lists it, so it stays
  out of commits;
- **managed** settings, which an organization deploys, apply above all of them.

When two files set the same key, the more specific one wins. Highest first: managed, the command line
(`--settings`), project local, shared project, user. Lists such as `permissions.allow` are combined across the files
instead. An `env` block is an ordinary key: when two files set the same variable, the higher file's value applies.

`settings.patch` sets up this project's shared file. It adds a `$schema` line, which gives editors autocomplete and
checks for the file, and an `env` block with `PYTEST_ADDOPTS` set to `-q`, so `python -m pytest` prints its short
summary for everyone who runs the tests through Claude Code.

## Run it (settings)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
source .venv/bin/activate
claude
```

Before you start, add `"env": {"PYTEST_ADDOPTS": "-v"}` to your user settings (`~/.claude/settings.json`). Then, in
Claude Code:

1. `! python -m pytest`: one line per test, from your user settings.
2. `! git apply settings.patch`, then `! python -m pytest` again: the short summary. The shared project file sets the
   same variable, and it sits above your user file. Claude Code applies a changed `env` block to the running session
   when the file is saved.
3. `! echo '{"env": {"PYTEST_ADDOPTS": "-v"}}' > .claude/settings.local.json`, then `! python -m pytest`: one line per
   test again, for you only. `! git status --short` lists the shared file, not the local one.
4. `/status`: its Setting sources line lists every settings file that loaded.

`git checkout -- . && git clean -fdx` puts the folder back (it also removes `.claude/settings.local.json`); remove
`PYTEST_ADDOPTS` from your user settings when you are done.

## customize: status line, theme and keys

Three files make Claude Code's screen and keys your own.

- `statusline.sh` is a status line: Claude Code runs it and shows what it prints in a row under the prompt. It
  receives the session as JSON on stdin and prints the model, how much of the context window is used, the session's
  estimated cost and the git branch. It needs `jq`. `sample-status.json` is a made-up session to try it on:
  `./statusline.sh < sample-status.json`.
- `keybindings.json` binds the chord `Ctrl+X` then `T` to `/theme`. Claude Code reads your shortcuts from
  `~/.claude/keybindings.json` and picks up changes to it without a restart.
- The theme and Vim editing are settings: `/theme` opens the theme picker, and `/config editorMode=vim` turns Vim
  keys on in the prompt (`/config editorMode=normal` turns them off).

## Run it (customize)

```bash
claude
```

Then, in Claude Code:

1. `! ./statusline.sh < sample-status.json`: the line the script prints for the sample session.
2. `! echo '{"statusLine": {"type": "command", "command": "./statusline.sh"}}' > .claude/settings.local.json`: the
   status line appears under the prompt, for you, in this project. Send a prompt and watch the context and cost
   move. To have it in every project, copy the script to `~/.claude/` and add the same `statusLine` block, with the
   script's full path, to `~/.claude/settings.json`.
3. `! cp keybindings.json ~/.claude/keybindings.json` (if you already have one, add the binding to it instead), then
   press `Ctrl+X`, then `T`: the theme picker opens. Arrow keys preview a theme; `Esc` leaves yours as it was.
4. `/config editorMode=vim`: `-- INSERT --` shows under the prompt; `Esc` switches to NORMAL mode and `i` back to
   INSERT. `/config editorMode=normal` turns it off.
5. `/focus` shows only your last prompt, a summary of the tool calls and the response. It needs the fullscreen
   renderer: `/tui fullscreen` switches to it and `/tui default` back.

`git checkout -- . && git clean -fdx` puts the folder back (it also removes `.claude/settings.local.json`); remove
`~/.claude/keybindings.json` when you are done, if you copied it.

## review: a change to review before it merges

`promo.patch` adds promo codes: `promo.py` looks up the code a customer types at checkout and takes its percentage
off the order, and one new test in `test_orders.py` checks that `WELCOME10` takes 10% off four mugs. All 6 tests pass.
Read the change yourself before you trust it, then have Claude Code review it too:

- `/code-review` reviews your branch's changes for correctness bugs in a background subagent and reports what it
  found. It works on any plan and counts toward your plan's usage like the rest of the session. `/review` is the
  same command.
- `/security-review` reviews the diff between your branch and `origin/HEAD` (your remote's default branch) for
  security vulnerabilities such as injection, and reports only the findings it is confident in.

## Run it (review)

```bash
git checkout -B main review                                            # main at this tag
git update-ref --no-deref refs/remotes/origin/HEAD 'review^{commit}'   # /security-review diffs against origin/HEAD
git switch -c promo-codes && git apply --index promo.patch && git commit -qm "Add promo codes"
python -m pytest -q
claude
```

Then, in Claude Code:

1. `/code-review`: the review runs in the background, and its findings arrive in the conversation when it finishes.
2. `/security-review`: a security pass over the same commit, with a severity, an exploit scenario and a
   recommendation for each finding.
3. Ask Claude to fix the findings you agree with, and review that change the same way.

`git switch main && git branch -D promo-codes && git remote set-head origin main` puts the folder back.

## github-actions: @claude on issues and pull requests

Two workflows in `.github/workflows/` run Claude Code on GitHub's own runners with
[claude-code-action](https://github.com/anthropics/claude-code-action) `@v1`:

- `claude.yml` answers `@claude`: in a new issue, an issue or pull request comment, or a pull request review. On an
  issue, Claude works on a new branch (`claude/issue-<number>-…`), pushes its commits there and replies on the issue
  with a link to open the pull request. It does not open the pull request itself: you do.
- `claude-code-review.yml` reviews every pull request opened from a branch of this repository and posts the review
  on it: an inline comment on each issue it finds, or one summary comment when it finds none. It skips drafts.

Both authenticate with a Claude subscription (Pro, Max, Ultra, Team or Enterprise), through the repository secret
`CLAUDE_CODE_OAUTH_TOKEN`, so runs use the subscription instead of API billing. Only people with write access to the
repository can trigger them. Each run also uses GitHub Actions minutes (free on public repositories with GitHub's
standard runners). CLAUDE.md is read on every run, so its conventions apply on GitHub as they do on your machine.

## Run it (github-actions)

In your own copy of this repository (you need admin access to it):

1. Install the Claude GitHub App on that repository only: <https://github.com/apps/claude>.
2. In your own terminal, run `claude setup-token`. It opens your browser, and after you approve it prints a
   one-year token once and saves it nowhere. Add it as the repository secret `CLAUDE_CODE_OAUTH_TOKEN`
   (Settings > Secrets and variables > Actions), then clear your terminal. Never commit the token.
3. Put both workflow files on your default branch (`main`): GitHub runs issue and comment workflows from there.
4. Open an issue that mentions `@claude` with a small, specific request, for example:
   "@claude quote() raises KeyError for an unknown SKU. Make it raise ValueError, as CLAUDE.md says, add one test,
   and run the tests."
5. Watch the run under Actions, read Claude's reply on the issue, open the pull request from its link, and read the
   review the second workflow posts on it. Review the change yourself before you merge anything.

`/install-github-app`, run inside Claude Code in a checkout of your repository, does steps 1 to 3 for you (it opens a
pull request with the workflow files for you to merge). To remove everything: delete the two workflow files, delete
the secret, and uninstall the app if no other Claude feature uses it.
