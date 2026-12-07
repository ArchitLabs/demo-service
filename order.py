"""The app: print a customer's receipt for an order of one SKU.

    python order.py mug 10
"""
import argparse
import sys

from receipt import receipt


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="order.py", description="Print the receipt for an order of one SKU.")
    ap.add_argument("sku", help="the product, e.g. mug")
    ap.add_argument("quantity", type=int, help="how many")
    a = ap.parse_args(argv)
    try:
        lines = receipt(a.sku, a.quantity)
    except KeyError as e:
        print(f"error: unknown product: {e.args[0]}", file=sys.stderr)
        return 2
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
