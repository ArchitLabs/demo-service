"""The receipt check: run the app for every order in receipts.txt and compare what it prints
with the receipt the shop agreed on. Exit code 0 when every receipt matches.

    python check_receipts.py
"""
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def orders(text: str) -> list[tuple[list[str], list[str]]]:
    """receipts.txt as (the app's arguments, the receipt's lines), one per block."""
    out = []
    for block in text.strip().split("\n\n"):
        lines = [ln for ln in block.splitlines() if not ln.startswith("#")]
        if lines:
            out.append((shlex.split(lines[0].removeprefix("$ python order.py ")), lines[1:]))
    return out


def run(args: list[str]) -> list[str]:
    """What the app prints for one order, its output and its errors, line by line."""
    p = subprocess.run([sys.executable, "order.py", *args], cwd=HERE, capture_output=True, text=True)
    return (p.stdout + p.stderr).splitlines()


def first_difference(want: list[str], got: list[str]) -> tuple[str, str]:
    for k in range(max(len(want), len(got))):
        w = want[k] if k < len(want) else "(nothing)"
        g = got[k] if k < len(got) else "(nothing)"
        if w != g:
            return w, g
    return "", ""


def main() -> int:
    cases = orders((HERE / "receipts.txt").read_text())
    failed = []
    for args, want in cases:
        got = run(args)
        if got != want:
            failed.append((args, want, got))
    if not failed:
        print(f"all {len(cases)} receipts match")
        return 0
    print(f"{len(failed)} of {len(cases)} receipts differ")
    for args, want, got in failed:
        w, g = first_difference(want, got)
        print(f"FAIL  order.py {' '.join(args)}")
        print(f"      expected: {w}")
        print(f"      got:      {g}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
