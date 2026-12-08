"""PostToolUse hook on Edit|Write: format the Python file Claude just changed, with ruff.

Claude Code sends the tool call as JSON on stdin; `tool_input.file_path` is the file. The result is shown to you as a
one-line message (`systemMessage`). Install ruff with `pip install -r requirements-dev.txt`.
"""
import json
import subprocess
import sys
from pathlib import Path

path = json.load(sys.stdin).get("tool_input", {}).get("file_path", "")
if not path.endswith(".py"):
    sys.exit(0)
run = subprocess.run([sys.executable, "-m", "ruff", "format", path], capture_output=True, text=True)
if run.returncode == 0:
    said = (run.stdout.strip().splitlines() or ["done"])[-1]
elif "No module named ruff" in run.stderr:
    said = "ruff is not installed (pip install -r requirements-dev.txt)"
else:
    said = f"ruff could not format it (exit {run.returncode})"
print(json.dumps({"systemMessage": f"ruff format {Path(path).name}: {said}"}))
