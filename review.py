"""Review the uncommitted change with Claude Code in headless mode.

Pipes `git diff` into `claude -p`, asks for the review as JSON in a fixed
shape, prints it, and exits 1 when Claude finds a bug, so a script or a CI
job can stop on it. Runs on whatever `claude` is signed in to."""
import json
import subprocess
import sys

PROMPT = "Review this diff for bugs. List each bug in one short sentence."
SCHEMA = json.dumps({
    "type": "object",
    "properties": {
        "verdict": {"enum": ["pass", "fail"]},
        "bugs": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["verdict", "bugs"],
})

diff = subprocess.run(["git", "diff"], capture_output=True, text=True).stdout
if not diff:
    sys.exit("review: no change to review")

run = subprocess.run(
    ["claude", "-p", PROMPT, "--output-format", "json",
     "--json-schema", SCHEMA, "--max-turns", "5"],
    input=diff, capture_output=True, text=True)

out = json.loads(run.stdout)               # one object: the answer and its metadata
review = out.get("structured_output")      # the answer, in SCHEMA's shape
if out.get("is_error") or review is None:
    print(f"review: no answer ({out.get('subtype')})", file=sys.stderr)
    sys.exit(2)

print(f"review: {review['verdict'].upper()}  ({out['num_turns']} turns, "
      f"{out['duration_ms'] / 1000:.0f} s, ${out['total_cost_usd']:.2f} estimated)")
for bug in review["bugs"]:
    print(f"- {bug}")
sys.exit(1 if review["verdict"] == "fail" else 0)
