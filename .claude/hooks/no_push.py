"""PreToolUse hook on Bash: in this repo a person pushes, never Claude.

Claude Code sends the tool call as JSON on stdin. A command that runs `git push` is blocked: exit code 2, and the
message on stderr goes back to Claude. Every other command exits 0, so the normal permission flow decides.
"""
import json
import re
import sys

command = json.load(sys.stdin).get("tool_input", {}).get("command", "")
if re.search(r"\bgit\b[^;&|\n]*\bpush\b", command):
    print("Blocked: only a person pushes in this repo. Commit your work and ask the user to push.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
