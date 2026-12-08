"""A soak check: quote() for every SKU and every quantity from 1 to 100, again and again, for about a minute.

A long-running command to run in the background:

    python soak.py                  # about 60 seconds
    SOAK_SECONDS=5 python soak.py   # a short run

It prints a line every 10 seconds and a last line with the totals, and exits 1 if any quote failed.
"""
import os
import sys
import time

from catalog import PRICES
from quotes import quote


def main() -> int:
    seconds = float(os.environ.get("SOAK_SECONDS", "60"))
    start = time.monotonic()
    quotes, errors, next_report = 0, 0, 10.0
    while time.monotonic() - start < seconds:
        for sku in PRICES:
            for quantity in range(1, 101):
                try:
                    quote(sku, quantity)
                except Exception:  # a soak counts every failure
                    errors += 1
                quotes += 1
        time.sleep(0.5)
        elapsed = time.monotonic() - start
        if elapsed >= next_report:
            print(f"soak: {quotes} quotes, {errors} errors ({elapsed:.0f} s)", flush=True)
            next_report += 10.0
    print(f"soak: done: {quotes} quotes, {errors} errors in {time.monotonic() - start:.0f} s", flush=True)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
