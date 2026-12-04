"""Ask headless Claude Code the same thing twice, from the same files: first
with no CLAUDE.md in the folder, then with the project's short CLAUDE.md.
Both sessions run the same command, and Claude Code reads ./CLAUDE.md on its
own when a session starts. For each, the script prints a row per tool call,
what quote() now does for a SKU the catalog lacks, the tests, the diff, the
tokens and the cost. ANTHROPIC_API_KEY comes from the environment only."""
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
import threading
import time
from pathlib import Path

from prices import PRICES_DATE, cost_usd

ROOT = Path(__file__).resolve().parent
MEMO = ROOT / "CLAUDE.md"                     # the project's instructions for Claude
CLAUDE = "/opt/homebrew/bin/claude"          # Claude Code 2.1.311, native build
PROMPT = "Make quotes handle unknown products better."
ALLOWED = ["Read", "Edit", "Bash(python -m pytest *)"]
RULES = ["--model", "claude-opus-5-5",       # no --bare: bare mode skips CLAUDE.md
         "--tools", "Read,Edit,Bash",         # the only tools Claude has
         "--allowedTools", *ALLOWED,          # these run without asking
         "--permission-mode", "dontAsk",      # any other call that would ask: refused
         "--max-turns", "10", "--max-budget-usd", "0.25",
         "--no-session-persistence"]
QUIET = {"CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1",
         "DISABLE_TELEMETRY": "1", "DISABLE_ERROR_REPORTING": "1",
         "CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL": "1",
         "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}  # no notes of its own: CLAUDE.md only
PROBE = ("from quotes import quote\ntry:\n    print('returns', quote('teapot', 1))\n"
         "except Exception as e:\n    print(f'{type(e).__name__}: {e}')")
START = time.monotonic()
APART = {"stdin": subprocess.DEVNULL, "start_new_session": True}  # off the terminal


def summary(text: str) -> str:
    """pytest's result line, such as '5 passed', without its timing."""
    found = re.findall(r"(\d+ (?:failed|passed|errors?)\b.*?) in [\d.]+s", text)
    return found[-1] if found else "no test summary"


def run_tests() -> str:
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                         cwd=ROOT, capture_output=True, text=True, **APART).stdout
    return summary(out)


def probe() -> str:
    """What quote() does now for a SKU the catalog does not hold."""
    out = subprocess.run([sys.executable, "-B", "-c", PROBE], cwd=ROOT,
                         capture_output=True, text=True, timeout=20, **APART)
    lines = (out.stdout or out.stderr).strip().splitlines() or ["no output"]
    return printable(lines[-1][:60])


def snapshot() -> dict[str, str]:
    """The service's Python files and CLAUDE.md, by name: never the shell's
    own log, which the recording writes into this same folder."""
    files = [*ROOT.glob("*.py"), MEMO]
    return {p.name: p.read_text(errors="replace") for p in files if p.exists()}


def printable(text: str) -> str:              # a newline or an escape: a space
    return "".join(c if c.isprintable() else " " for c in text)


def short(path: str) -> str:
    """A path or command on one row, the session's folder dropped, cut to 34."""
    path = " ".join(printable(path).split())
    for root in (str(ROOT), str(ROOT).removeprefix("/private")):
        path = path.replace(root + "/", "").replace(root, ".")
    return path if len(path) <= 34 else path[:33] + "…"


def show(n: int, call: dict, result: dict) -> None:
    """One row per tool call: its number, tool, target and what came back."""
    args = call.get("input") if isinstance(call.get("input"), dict) else {}
    target = short(str(args.get("file_path") or args.get("command") or ""))
    text = result.get("content") or ""
    if not isinstance(text, str):                # blocks: keep their text only
        text = " ".join(str(b.get("text") or "") for b in text if isinstance(b, dict))
    if result.get("is_error"):
        outcome = "refused" if "permission" in text.lower() else "error"
    elif "pytest" in target:
        outcome = summary(text)
    else:
        outcome = "ok"
    print(f"{n:>2} {short(str(call.get('name') or '?')):<5} {target:<34} -> {outcome}")


def session(limit: float, first: bool) -> tuple[dict | None, int]:
    """Run Claude Code once; print a row per tool call; return its result and calls."""
    home = ROOT / ".session-home"                # Claude Code's own files go here, so
    env = {**os.environ, **QUIET, "HOME": str(home),  # no login or settings of yours
           "CLAUDE_CONFIG_DIR": str(home / ".claude"),  # are read: the API key only
           "CLAUDE_CODE_TMPDIR": str(home)}      # its temp files too, not /tmp
    cmd = [CLAUDE, "-p", PROMPT, *RULES, "--output-format", "stream-json", "--verbose"]
    proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, encoding="utf-8",
                            errors="replace", **APART)  # nothing it runs reaches the screen
    timer = threading.Timer(limit, proc.kill)    # both sessions end inside 180 s
    timer.start()
    calls, steps, result, why = {}, 0, None, ""
    try:
        for line in proc.stdout:
            try:                                 # one event; an odd shape is skipped
                event = json.loads(line) if line.startswith("{") else {}
                if not isinstance(event, dict):
                    continue
                if first and event.get("type") == "system" and event.get("subtype") == "init":
                    print(f"claude -p: model {event.get('model')}, mode {event.get('permissionMode')}")
                    print(f"tools: {', '.join(map(str, event.get('tools') or []))}")
                msg = event.get("message")       # a dict on assistant and user events
                content = msg.get("content") if isinstance(msg, dict) else None
                for block in content if isinstance(content, list) else []:
                    if not isinstance(block, dict):
                        continue
                    if block.get("type") == "tool_use":
                        calls[block.get("id")] = block
                    elif block.get("type") == "tool_result" and block.get("tool_use_id") in calls:
                        steps += 1
                        show(steps, calls.pop(block["tool_use_id"]), block)
                if event.get("type") == "result":
                    result = event
            except (ValueError, TypeError, AttributeError, KeyError):
                continue                         # not one whole event, or another shape
    except Exception as error:                   # name what broke, never a value
        why = f"wrapper error {type(error).__name__}"
        proc.kill()
    proc.wait()
    if timer.finished.is_set() and not why:      # the watchdog fired
        why = f"stopped at {limit:.0f} s"
    timer.cancel()
    if result is None or result.get("is_error") or why:
        why = why or (result or {}).get("subtype") or "no result event"
        print(f"claude: session ended: {short(str(why))}, exit {proc.returncode}")
    return result, steps


def changes(old: dict[str, str], names: set[str]) -> int:
    """Print what the session changed, then put every file back as it was."""
    new = snapshot()
    changed = sorted(n for n in new if new[n] != old.get(n))
    for name in changed:
        rows = [r for r in difflib.unified_diff(old.get(name, "").splitlines(),
                                                new[name].splitlines(), lineterm="", n=0)
                if r[:1] in "+-" and not r.startswith(("+++", "---"))]
        print(f"diff {short(name)}" + ("" if name in old else " (new file)"))
        for row in rows[:8]:
            print(printable(row[:78]))
        if len(rows) > 8:
            print(f"… {len(rows) - 8} more changed lines")
    for name, text in old.items():               # the next session starts the same,
        (ROOT / name).write_text(text)           # CLAUDE.md back in its place
    for p in ROOT.iterdir():                     # anything else the session made
        if p.name not in names and p.name[0] not in "._":
            if p.name not in new:
                print(f"new {'folder' if p.is_dir() else 'file'} {short(p.name)}")
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    return len(changed)


def spend(result: dict) -> tuple[float, int]:
    """Print the session's tokens and cost; return its dollars and output tokens."""
    usage = result.get("modelUsage") or {}
    keys = ("inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens")
    t = [sum(u.get(k, 0) for u in usage.values()) for k in keys]
    print(f"{result.get('num_turns')} turns; tokens in {t[0]:,}, cache write {t[1]:,}, "
          f"cache read {t[2]:,}, out {t[3]:,}")
    usd, unpriced = 0.0, []
    for model, use in usage.items():
        price = cost_usd(model, use)
        if price is None:                        # not in prices.py: Claude Code's estimate
            price, unpriced = use.get("costUSD", 0.0), unpriced + [model]
        usd += price
    note = f" ({', '.join(unpriced)} at Claude Code's estimate)" if unpriced else ""
    print(f"spent: ${usd:.4f}{note}")
    return usd, t[3]


def one(label: str, old: dict[str, str], names: set[str]) -> tuple:
    """One session, then its answer, the checks, its changes and its spend."""
    left = 165 - (time.monotonic() - START)      # both sessions inside the kit's 180 s
    result, calls = session(min(80, left) if label == "without" else left,
                            first=label == "without")
    answer = " ".join(printable(str((result or {}).get("result") or "no answer")).split())
    for row in textwrap.wrap(f"claude: {answer.replace('**', '')}", 76, max_lines=2,
                             placeholder=" …"):
        print(row)
    time.sleep(2)                                # a beat to read the answer
    print(f"tests after: {run_tests()}")
    print(f"after: quote('teapot', 1) -> {probe()}")
    files = changes(old, names)
    usd, out = spend(result) if result else (0.0, 0)
    return label, calls, files, out, usd, result is not None


def main() -> int:
    sys.stdout.reconfigure(line_buffering=True)  # every row is on screen as printed
    print(f"tests before: {run_tests()}")
    print(f"before: quote('teapot', 1) -> {probe()}")
    print(f"prompt: {PROMPT}")
    (ROOT / ".session-home").mkdir(exist_ok=True)
    old, names = snapshot(), {p.name for p in ROOT.iterdir()}
    try:
        print("== without CLAUDE.md ==")
        MEMO.unlink()                            # the same folder, CLAUDE.md taken out
        table = [one("without", old, names)]
        print(f"== with CLAUDE.md ({len(old[MEMO.name].splitlines())} lines) ==")
        table.append(one("with", old, names))
    finally:
        MEMO.write_text(old[MEMO.name])          # CLAUDE.md is always put back
    print(f"{'session':<9}{'tool calls':>11}{'files changed':>15}{'tokens out':>12}{'cost':>10}")
    for label, calls, files, out, usd, _ in table:
        print(f"{label:<9}{calls:>11}{files:>15}{out:>12,}{'$' + format(usd, '.4f'):>10}")
    print(f"cost: ${sum(row[4] for row in table):.4f} at the list prices of {PRICES_DATE}")
    return 0 if all(row[-1] for row in table) else 1


if __name__ == "__main__":
    sys.exit(main())
