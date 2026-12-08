"""Stop hook: when Claude finishes responding, ring the terminal bell and say so, with how many files changed.

The bell is a terminal escape sequence (`terminalSequence`) that Claude Code writes for the hook: a hook has no
terminal of its own. The line is a `systemMessage`. Nothing leaves this machine.
"""
import json
import subprocess
import sys

event = json.load(sys.stdin)
status = subprocess.run(["git", "-C", event.get("cwd") or ".", "status", "--porcelain"],
                        capture_output=True, text=True).stdout
changed = len([line for line in status.splitlines() if line.strip()])
print(json.dumps({"systemMessage": f"Claude is done. Files changed: {changed}", "terminalSequence": "\u0007"}))
