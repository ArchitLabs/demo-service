"""A first Claude Code session, run headless so every step shows: the tests
fail, Claude Code reads, edits and re-runs them, and the diff is printed.

The rules stand in for the permission prompts of an interactive session:
Claude may read, edit and run the tests; any other call that would ask is
refused (dontAsk). ANTHROPIC_API_KEY comes from the environment, never a file."""
import difflib
import json
import os
import re
import subprocess
import sys
import textwrap
import threading
import time
from pathlib import Path

from prices import PRICES_DATE, cost_usd

ROOT = Path(__file__).resolve().parent
CLAUDE = "/opt/homebrew/bin/claude"         # Claude Code 2.1.311, native build
PROMPT = ("The tests fail. Find the bug and fix the code, not the tests. "
          "Check your fix with: python -m pytest -q")
ALLOWED = ["Read", "Edit", "Bash(python -m pytest *)"]
RULES = ["--bare",                           # no hooks, CLAUDE.md or MCP; API key only
         "--model", "claude-opus-5-5",
         "--tools", "Read,Edit,Bash",        # the only tools Claude has
         "--allowedTools", *ALLOWED,         # these run without asking
         "--permission-mode", "dontAsk",     # any other call that would ask: refused
         "--max-turns", "10", "--max-budget-usd", "0.50",
         "--no-session-persistence"]
QUIET = {"CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1",
         "DISABLE_TELEMETRY": "1", "DISABLE_ERROR_REPORTING": "1"}
WATCHED = ["catalog.py", "pricing.py", "quotes.py", "test_orders.py"]  # changes shown


def summary(text: str) -> str:
    """pytest's result line, such as '1 failed, 3 passed', without its timing."""
    found = re.findall(r"(\d+ (?:failed|passed|errors?)\b.*?) in [\d.]+s", text)
    return found[-1] if found else "no test summary"


def run_tests() -> tuple[str, list[str]]:
    """Run the tests; return pytest's summary and the names of failing tests."""
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                         cwd=ROOT, capture_output=True, text=True).stdout
    return summary(out), re.findall(r"^FAILED \S+::(\w+)", out, re.M)


def snapshot() -> dict[str, str]:
    """The watched files' text, to compare after the session."""
    return {name: (ROOT / name).read_text() for name in WATCHED}


def short(path: str) -> str:
    """A path or command with the session's folder dropped, cut to 34 characters."""
    for root in (str(ROOT), str(ROOT).removeprefix("/private")):
        path = path.replace(root + "/", "").replace(root, ".")
    return path if len(path) <= 34 else path[:33] + "…"


def show(n: int, call: dict, result: dict) -> None:
    """One row per tool call: its number, tool, target and what came back."""
    args = call.get("input") if isinstance(call.get("input"), dict) else {}
    target = short(str(args.get("file_path") or args.get("command") or ""))
    text = result.get("content") or ""
    if not isinstance(text, str):               # blocks: keep their text only
        text = " ".join(str(b.get("text") or "") for b in text if isinstance(b, dict))
    if result.get("is_error"):
        outcome = "refused" if "permission" in text.lower() else "error"
    elif "pytest" in target:
        outcome = summary(text)
    else:
        outcome = "ok"
    print(f"{n:>2} {str(call.get('name') or '?'):<5} {target:<34} -> {outcome}", flush=True)


def session() -> dict | None:
    """Run Claude Code once, print a row per step, return its result event."""
    home = ROOT / ".session-home"               # Claude Code's own files go here
    home.mkdir(exist_ok=True)
    env = {**os.environ, **QUIET, "HOME": str(home),
           "CLAUDE_CODE_TMPDIR": str(home)}     # its temp files too, not /tmp
    cmd = [CLAUDE, "-p", PROMPT, *RULES, "--output-format", "stream-json", "--verbose"]
    proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            encoding="utf-8", errors="replace")
    timer = threading.Timer(150, proc.kill)     # stop well inside the kit's 180 s
    timer.start()
    calls, steps, result, why = {}, 0, None, ""
    try:
        for line in proc.stdout:
            try:                                # one event; an odd shape is skipped
                event = json.loads(line) if line.startswith("{") else {}
                if not isinstance(event, dict):
                    continue
                if event.get("type") == "system" and event.get("subtype") == "init":
                    print(f"claude -p: model {event.get('model')}, mode {event.get('permissionMode')}")
                    print(f"tools: {', '.join(map(str, event.get('tools') or []))}")
                    print(f"allowed without asking: {', '.join(ALLOWED)}", flush=True)
                msg = event.get("message")      # a dict on assistant and user events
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
                continue                        # not one whole event, or another shape
    except Exception as error:                  # name what broke, never a value
        why = f"wrapper error {type(error).__name__}"
        proc.kill()
    proc.wait()
    if timer.finished.is_set() and not why:     # the watchdog fired
        why = "stopped at 150 s"
    timer.cancel()
    if result is None or result.get("is_error") or why:
        why = why or (result or {}).get("subtype") or "no result event"
        print(f"claude: session ended: {why}, exit {proc.returncode}", flush=True)
    return result


def cost_rows(result: dict) -> None:
    """Tokens and cost from Claude Code's per-model usage, at the dated prices."""
    usage = result.get("modelUsage") or {}
    keys = ("inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens")
    t = [sum(u.get(k, 0) for u in usage.values()) for k in keys]
    print(f"{result.get('num_turns')} turns; tokens in {t[0]:,}, cache write {t[1]:,}, "
          f"cache read {t[2]:,}, out {t[3]:,}")
    total, unpriced = 0.0, []
    for model, use in usage.items():
        usd = cost_usd(model, use)
        if usd is None:                         # not in prices.py: Claude Code's estimate
            usd, unpriced = use.get("costUSD", 0.0), unpriced + [model]
        total += usd
    note = f" ({', '.join(unpriced)} at Claude Code's estimate)" if unpriced else ""
    print(f"cost: ${total:.4f} at the list prices of {PRICES_DATE}{note}")


def main() -> int:
    before, failing = run_tests()
    print(f"tests before: {before}")
    for name in failing:
        print(f"  failing: {name}")
    for row in textwrap.wrap(f"prompt: {PROMPT}", 76):
        print(row, flush=True)
    old = snapshot()
    result = session()
    if result is None:
        return 1
    answer = " ".join(str(result.get("result") or result.get("subtype")).split())
    for row in textwrap.wrap(f"claude: {answer.replace('**', '')}", 76, max_lines=2,
                             placeholder=" …"):
        print(row, flush=True)
    time.sleep(2)                               # a beat to read the answer
    after, _ = run_tests()
    print(f"tests after: {after}")
    new = snapshot()
    for path in sorted(p for p in new if new[p] != old.get(p)):
        print(f"diff {path}")
        for row in difflib.unified_diff(old.get(path, "").splitlines(),
                                        new[path].splitlines(), lineterm="", n=0):
            if row[:1] in "+-" and not row.startswith(("+++", "---")):
                print(row)
    cost_rows(result)
    return 0 if "passed" in after and "failed" not in after else 1


if __name__ == "__main__":
    sys.exit(main())
