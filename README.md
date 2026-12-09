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

## subagents: research in a subagent, and a read-only checker

A subagent is a helper Claude Code starts for a side task. It works in its own context window and sends back a
summary, so the files it reads and the searches it runs stay out of your conversation. Its work counts toward your
plan's usage like the rest of the session.

- Claude Code comes with built-in subagents: **Explore** searches and reads code and cannot edit it;
  **general-purpose** can explore and change things.
- `.claude/agents/convention-checker.md` is a custom subagent for this project. Its front matter gives its name, the
  description Claude reads to decide when to use it, the tools it may use and its model; the text below the front
  matter is its instructions. `tools: Read, Grep, Glob` means it can read and search, and has no tool that edits a
  file or runs a command. `model: haiku` runs it on a smaller, cheaper model. Commit the folder and everyone who
  clones the project gets the same subagent.
- `/subtask <task>` starts a fork: a subagent that begins with your whole conversation instead of an empty context.
  It runs in the background while you keep working, and its result comes back into the conversation. It needs at
  least one earlier turn in the conversation.

`/agents` no longer opens a wizard: ask Claude to create or change a subagent, or edit the files in `.claude/agents/`
(this project) or `~/.claude/agents/` (all your projects) yourself.

## Run it (subagents)

```bash
claude
```

Then, in Claude Code:

1. `Use the Explore subagent to find every place this service checks its input. Answer in five lines or fewer.`
   Explore searches the code in its own context, and its summary comes back. `/context` shows how much of your
   conversation that took.
2. `Use the convention-checker agent to check quotes.py, receipt.py and catalog.py against CLAUDE.md.`
3. `/subtask draft one pytest test for the first breach the checker reported; show it here and write no file`

`git checkout -- . && git clean -fdx` puts the folder back.

## worktrees: parallel sessions that don't collide

A git worktree is a second working folder of the same repository, with its own files and its own branch. Give each
Claude Code session or subagent its own worktree and they can change the same files at the same time without
overwriting each other; your own checkout stays as it was.

- `claude --worktree <name>` (or `-w <name>`) creates `.claude/worktrees/<name>/` on a new branch `worktree-<name>`
  and starts Claude Code in it. Run it again with another name in a second terminal for a second, separate session.
- A new worktree holds only the files git tracks. `.worktreeinclude` (`.gitignore` syntax) lists the gitignored
  files Claude Code copies into every worktree it creates: here `.env`, made from `env.example`.
- `.claude/settings.json` sets `"worktree": {"baseRef": "head"}`, so a new worktree starts from the commit you have
  checked out (this tag) instead of the remote's default branch.
- `.gitignore` lists `.claude/worktrees/`, so the worktrees never show up as untracked files in your checkout.
- `.claude/agents/feature-builder.md` is a subagent with `isolation: worktree`: every time Claude starts it, it works
  in a worktree of its own. A subagent worktree with no changes is removed when the subagent finishes; one with
  changes stays until Claude Code's periodic sweep or `git worktree remove`.
- When you exit a `--worktree` session that has changes, Claude Code asks whether to keep or remove the worktree.
  Removing it deletes the folder, its branch and the changes in them.

## Run it (worktrees)

```bash
cp env.example .env
claude --worktree unknown-sku
```

1. In that session: `Make an unknown SKU raise ValueError instead of KeyError, add one test, and run the tests.`
   Then `/exit` and choose **Keep worktree**. `cat .claude/worktrees/unknown-sku/.env` shows the copied file;
   `git status` shows your own checkout untouched.
2. `claude`, then: `Use two feature-builder agents at the same time. One makes quote() reject more than 100 items.
   The other adds a pen at $1.75 to the catalog.` Each agent works in its own worktree.
3. `/exit`, then `git worktree list`: your checkout and one worktree per change.

`git worktree list` shows them all; `git worktree remove --force <path>` and `git branch -D <branch>` remove one
(`git worktree unlock <path>` first if git says it is locked). Then `git checkout -- . && git clean -fdx` puts the
folder back.

## agent-view: background sessions you dispatch and watch

Agent view (`claude agents`, a research preview) is one screen for every Claude Code session running in the
background: which are working, which need you, which are done. Each background session is a full conversation that
keeps going without a terminal; you open it when you want it.

- `soak.py` is a long-running command: quote() for every SKU and quantity, for about a minute. Ask Claude to run it
  in the background and the session stays free; `/tasks` shows what is still running.
- `/background` (or `/bg`) moves the session you are in to the background and frees the terminal. Its background
  command keeps running there.
- In `claude agents`, every prompt you type starts a new background session. Before it edits a file, a dispatched
  session moves into a worktree of its own under `.claude/worktrees/`, so two of them can change the same files.
  `Space` peeks at a row, `Enter` opens it, `←` on an empty prompt goes back to the list, `Esc` leaves.
- Your sessions can message each other: ask Claude to ask another session something, and the answer comes back as a
  message. `/list-agents` shows which sessions it can reach.
- `.claude/settings.json` allows edits, the tests, `python soak.py` and the two messaging tools, so a session nobody
  is watching does not stop to ask. `CLAUDE.md` says to leave git to you, so the sessions do not commit.

## Run it (agent view)

```bash
claude
```

1. `Run python soak.py in the background. While it runs, tell me in two lines what it checks.` Then `/tasks`
   (`Esc` closes it) and `/background`.
2. `claude agents`, then type two prompts, each followed by Enter: `Make quote() reject more than 100 items with
   ValueError, add one test, and run the tests.` and `Add a pen at $1.75 to the catalog, add one test, and run the
   tests.` Watch the rows move from Working to Completed; `Space` on a row shows its result.
3. Open the soak session (`Enter` on its row), run `/list-agents`, then: `Ask the session that added the pen which
   test it added, and tell me its answer.` `←` goes back to the list, `Esc` leaves.
4. `git worktree list` shows one worktree per dispatched session; `git status` shows your checkout unchanged.

Every background session keeps running until you stop it: `Ctrl+X` on a row stops it, and `Ctrl+X` again within two
seconds deletes it and its worktree. From the shell, `claude agents --json --all` lists them, `claude stop <id>` and
`claude rm <id>` stop and remove one, and `claude daemon stop --any` stops the background service and every session
it runs. Then `git worktree list`, and `git worktree remove --force <path>` for any worktree left.

## agent-teams: a lead and its teammates

An agent team is several Claude Code sessions working together: one session, the lead, splits the work, starts the
teammates and collects their results; the teammates share a task list, each works in its own context, and they message
each other directly. Agent teams are experimental and off by default.

- `.claude/settings.json` turns them on for this project: `"env": {"CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"}`.
- Teammates all work in the same checkout, with no worktree of their own, so the work is split by file: each teammate
  owns the files it edits. `test_catalog.py` and `test_quotes.py` give the catalog and quote() a test file each, and
  `CLAUDE.md` says a change's test goes in its module's test file, so two teammates never edit the same file.
- The teammates run inside the lead's terminal. `↓` selects one in the panel under the input box, `Enter` shows its
  session (type there to message it), and `Enter` on the lead's row goes back. `Ctrl+T` shows the shared task list.
- Every teammate is a separate Claude instance with its own context, so a team uses several times the tokens of one
  session. `/usage` shows the session's tokens by model. Keep tasks small, use few teammates, and shut them down when
  they are done.

## Run it (agent teams)

```bash
claude
```

1. `Create an agent team of three teammates on Sonnet. pen adds a pen at $1.75 to the catalog and owns catalog.py and
   test_catalog.py. cap makes quote() reject more than 100 items with ValueError and owns quotes.py and
   test_quotes.py. check waits for both, runs the tests and messages each of them what it found. Nobody edits a file
   it does not own.`
2. While they work: `Ctrl+T` shows the task list (`Ctrl+T` again hides it); `↓` to a teammate and `Enter` shows its
   session; `Enter` on the lead's row goes back.
3. When the lead reports, `/usage` shows the tokens the session used, by model (`Esc` closes it).
4. `Ask all three teammates to shut down.` Then `/exit`.
5. `git diff --stat` shows the four files the teammates changed, one owner each; `python -m pytest -q` runs the tests.

Claude Code removes the team's config when the lead's session exits; the task list stays under
`~/.claude/tasks/`. `git checkout -- . && git clean -fdx` puts the folder back.

## workflows: many subagents, one script

A dynamic workflow is a JavaScript script that Claude writes for your task and a runtime runs in the background: it
starts the subagents, passes their results between them and hands Claude one answer at the end. The plan lives in the
script, not in Claude's turns, so you can read it before it runs, save it and run it again.

- `shipping.py` has one planted bug: its comment says orders of $25.00 or more ship free, but the code charges the flat
  rate at exactly $25.00. `test_shipping.py` checks $30.00 and $10.00, so the tests pass and miss it.
- Ask for a workflow in plain words (or include the word `ultracode`). Claude Code shows the plan's phases and asks
  `Run a dynamic workflow?` before anything runs; `View raw script` shows the script itself.
- `/workflows` shows the run: each phase with its agents (`Enter` opens a phase, then an agent; `Esc` goes back). When
  the run is done, `s` saves its script to `.claude/workflows/`, and it becomes a command, `/<name>`, that anyone who
  clones the repository can run again.
- `/deep-research` is a workflow that ships with Claude Code; `/batch` is a skill that splits one large change across
  worktree agents. Both show in the `/` menu.
- `.claude/settings.json` allows `python -c`, so an agent that checks a finding by running one line of Python does not
  stop the run to ask. Workflows count toward your plan's usage: keep the first run small. On Pro, turn them on from
  the Dynamic workflows row in `/config`.

## Run it (workflows)

```bash
claude
```

1. `Use a workflow to check shipping.py and receipt.py for bugs: one reviewer agent per file, then one verifier agent
   that tries to disprove each finding by running Python. Three agents in all, on Sonnet at low effort. Report only
   what the verifier confirms, and change no files.`
2. At `Run a dynamic workflow?`, choose `View raw script` to read the script, then `Yes, run it`.
3. `/workflows` shows the phases and their agents while it runs (`Esc` closes it). Claude reports when the run ends.
4. `/workflows` again, `s`, `Enter`: the script is saved to `.claude/workflows/`. Type `/` and its name: it is a command
   now, in the same menu as `/deep-research` and `/batch`. Then `/exit`.
5. `git status --short` shows the new `.claude/workflows/` folder; `head -n 40 .claude/workflows/*.js` shows the
   script: its `meta` block and its `agent()` calls.

`git checkout -- . && git clean -fdx` puts the folder back.

## goal: keep working until the tests pass

`/goal` sets a completion condition for the session. After every turn a separate, small model reads the conversation
and checks the condition: not yet met, and Claude starts another turn on its own; met, and the goal clears itself. You
type the condition once instead of a prompt per step.

- `coupons.py` has three planted bugs, and three of the five tests in `test_coupons.py` fail: `SAVE10` on $50.00
  returns the discount instead of the new total, an order of exactly $20.00 gets no coupon though the comment says
  $20.00 or more does, and an unknown code raises `KeyError` instead of `ValueError`.
- The condition below asks for one fix per turn, so each check shows: `Goal not yet met… continuing` after a turn
  that leaves a test failing, `Goal achieved` (with the time, the turns and the tokens) when the tests pass.
- The checker reads only the conversation: it runs nothing itself, so the condition names the command whose output
  proves it, `python -m pytest -q`. A turn limit in the condition (`or stop after 5 turns`) bounds the loop; the goal
  also clears if the checker judges it impossible, or after an error you have to fix. `/goal clear` stops it early.
- `.claude/settings.json` already allows `python -m pytest` and edits, so the turns run without asking. A goal does
  not change your permission mode: anything not allowed still asks.
- Each check is a model call billed on top of the turns; `/usage` shows it as its own model's row.

## Run it (goal)

```bash
python -m pytest -q
claude
```

1. `python -m pytest -q` shows `3 failed, 13 passed`.
2. In Claude Code: `/goal python -m pytest -q passes with no failures, and test_coupons.py is unchanged. Fix one
   failing test per turn: make one fix, run python -m pytest -q, then end your turn. Or stop after 5 turns.`
3. Watch the turns: a check after each one, until `Goal achieved`.
4. `/goal` shows the achieved goal: its condition, time, turns and tokens (`Esc` closes it). `/goal clear` prints
   `No goal set`: it cleared itself. `/usage` shows the tokens by model. Then `/exit`.
5. `git diff --stat` shows `coupons.py` changed and the tests untouched; `python -m pytest -q` passes.

`git checkout -- . && git clean -fdx` puts the folder back.

## headless: script it with claude -p

`claude -p` runs Claude Code without its interactive screen: it takes the prompt, does the work, prints the answer
and exits, with exit code 0 when the run succeeds. Nobody is there to answer a permission question, so a call that
would ask is denied unless something allowed it first.

- `coupons.py` is fixed now, and `python -m pytest -q` passes. `coupons.patch` adds a `FIVEOFF` code that takes $5.00
  off, and one test for it. With the patch applied all 17 tests pass, but the flat discount skips the $20.00 minimum
  and can make a small order's total negative.
- `--output-format json` prints one JSON object: the answer in `result`, with `is_error`, `num_turns`,
  `total_cost_usd` (an estimate), `session_id` and `permission_denials` beside it. `--output-format stream-json
  --verbose` prints one JSON object per event while the run goes on.
- `--allowedTools` lists what may run without asking, in permission-rule syntax:
  `"Bash(git apply *),Bash(python -m pytest *)"`.
- `git diff | claude -p "…"` pipes the change in, so Claude needs no permission to read it.
- `review.py` does the same from Python: it pipes `git diff` into `claude -p` with `--output-format json` and
  `--json-schema`, reads the verdict from `structured_output`, prints the bugs, and exits 1 when there are any.
- `claude -p` uses the same sign-in as `claude`. `--bare` starts faster and skips hooks, skills and CLAUDE.md, but it
  needs `ANTHROPIC_API_KEY`: it never reads a subscription sign-in.

## Run it (headless)

```bash
claude -p "In one sentence, what does coupons.py do?"
```

1. `claude -p "Apply coupons.patch with git apply, then run python -m pytest -q. Change no file any other way."
   --output-format json | jq '{is_error, num_turns, total_cost_usd, session_id, permission_denials, result}'`: the
   JSON lists `git apply` under `permission_denials`, and `git status --short` shows nothing changed.
2. The same request with `--allowedTools "Bash(git apply *),Bash(python -m pytest *)" --output-format stream-json
   --verbose | jq -c '{type, subtype, run: .message.content[0].input.command}'`: one line per event, and `git status
   --short` shows `coupons.py` and `test_coupons.py` changed.
3. `git diff | claude -p "Review this diff for bugs. Answer in three short lines."`
4. `python -m pytest -q` passes (17 tests). `python review.py` prints `FAIL` and the bugs it found; `echo $?` prints
   `1`.

`git checkout -- . && git clean -fdx` puts the folder back.

## remote-control: steer this session from a browser or your phone

Remote Control connects claude.ai/code, or the Code tab of the Claude app, to a Claude Code session running on your
own machine. The browser or the phone is only a window into that session: Claude keeps running in your terminal, so
it reads your local files and runs your tests on your machine.

- `export_orders.py` writes `orders_today.csv`, a stand-in for an export from the shop's database. `.gitignore` lists
  it, so it stays on this machine and is never on GitHub: only a session on this machine can read it.
- `test_shipping.py` has one more test, `test_an_order_of_exactly_25_ships_free`. It fails on the code as it is.
- Remote Control needs a claude.ai sign-in (Pro, Max, Ultra, Team or Enterprise); API keys are not supported. On
  Team and Enterprise, an Owner turns it on first.

## Run it (remote-control)

```bash
python export_orders.py
git check-ignore -v orders_today.csv
claude
```

1. In the session: `check orders_today.csv: which orders were charged shipping they shouldn't have been? change
   nothing yet`. Claude reads the file on your machine and names the orders of exactly 25.00.
2. `/remote-control demo-service`, and select **Enable Remote Control** the first time. The session prints a
   claude.ai/code link.
3. Open that link in a browser (signed in to the same claude.ai account), or open the Code tab of the Claude app and
   pick `demo-service`. The conversation so far is there.
4. From the browser or the phone: `fix it, then run the tests`. The edit and the test run happen in your terminal,
   on your machine: `17 passed`.
5. `/mobile` shows a QR code for the Claude app. `/remote-control` again opens the status panel: **Disconnect this
   session**. Then `/exit`.

`git status --short` shows ` M shipping.py`. `git checkout -- . && git clean -fdx` puts the folder back.

## projects: hand Claude a stream of work that runs in the cloud

A project at claude.ai/code is one ongoing conversation. You send it work, and Claude starts a thread for each task:
a cloud session with its own branch, which keeps going after you close your laptop. Every thread starts from the
project's instructions and memory and from this repository's `CLAUDE.md`.

- The base branch for this demo is `projects-demo`, at the same commit as this tag. Threads branch from it and open
  draft pull requests against it, so each pull request holds only its own fix.
- Three small fixes wait here, each in its own file:
  - `shipping.py`: an order of exactly $25.00 is still charged shipping (`test_an_order_of_exactly_25_ships_free`
    fails).
  - `quotes.py`: `quote()` for an unknown SKU raises `KeyError`; the service's rule is a `ValueError`.
  - `coupons.py`: coupon codes are case-sensitive, so `save10` is refused.
- Projects are in public beta on Pro, Max, Ultra, Team and Enterprise, rolling out on Pro, Max and Ultra. The
  repository must be on github.com, your connected GitHub account needs push access, and the Claude GitHub App must
  be installed on it.

## Run it (projects)

1. At claude.ai/code, select **Projects**, then **New project**. Name it `demo-service fixes` and create it.
2. In the project conversation: `Add the repository ArchitLabs/demo-service to this project. Remember for every
   thread: branch from projects-demo, open one draft pull request against projects-demo, run python -m pytest -q
   before you call work done, and stop watching the pull request once it is open.`
3. Then: `Three fixes, one thread each, start them now without asking me: 1) an order of exactly $25.00 is still
   charged shipping; 2) quote() for an unknown SKU raises KeyError, make it a ValueError; 3) coupon codes should work
   in any case, like save10.`
4. Watch the **Overview** pane: three threads under **Working**, then **Ready for review** as each opens its pull
   request. Open a thread to read what it did.

When you are done, archive or delete the project, then close the pull requests and delete their branches on GitHub.
