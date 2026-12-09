"""Today's orders, exported from the shop on this laptop to orders_today.csv: each order's total and the shipping it
was charged by shipping.py. The file is in .gitignore, so it stays on this machine: it is never pushed to GitHub.

    python export_orders.py
"""
import csv
from pathlib import Path

from shipping import shipping

OUT = Path(__file__).resolve().parent / "orders_today.csv"

# (order, total in dollars): a stand-in for the shop's own database
TODAY = [("A-1001", 8.50), ("A-1002", 12.00), ("A-1003", 18.75), ("A-1004", 24.99), ("A-1005", 25.00),
         ("A-1006", 31.40), ("A-1007", 42.10), ("A-1008", 9.99), ("A-1009", 25.00), ("A-1010", 56.00),
         ("A-1011", 25.01), ("A-1012", 19.95)]


def main() -> None:
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["order", "total", "shipping_charged"])
        for order, total in TODAY:
            w.writerow([order, f"{total:.2f}", f"{shipping(total):.2f}"])
    print(f"exported {len(TODAY)} orders to {OUT.name} (git ignores it: it stays on this machine)")


if __name__ == "__main__":
    main()
