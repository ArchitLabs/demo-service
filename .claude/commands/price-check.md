---
description: Show the receipt for an order of one SKU, and how close it is to the bulk discount.
argument-hint: "[sku] [quantity]"
disable-model-invocation: true
allowed-tools: Bash(python -c *)
---

Show the receipt for $1 x $0. Run exactly:

python -c "from receipt import receipt; print(*receipt('$0', $1), sep='\n')"

Then say in one line whether the bulk discount applied. If it did not, say how
many more items would get it (BULK_MIN_ITEMS in pricing.py). Change no file.
