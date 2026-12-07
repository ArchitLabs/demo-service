---
name: add-sku
description: Adds a product (a SKU) to the catalog or changes its price, the team's way. Use when the user asks to add, sell, rename or reprice a product.
---

# Add a product to the catalog

1. Read [sku-rules.md](sku-rules.md) first, and name the SKU by its rules.
2. Add the SKU to `PRICES` in catalog.py, keeping the keys in alphabetical order.
3. Add one test to test_orders.py, named `test_<sku>_price` with underscores for
   hyphens, that checks `quote("<sku>", 1)` equals the unit price.
4. Run `python -m pytest -q` and report the result in one line.

Change no other file.
