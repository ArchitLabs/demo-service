"""Receipts: the lines a customer sees for an order of one SKU."""
from catalog import unit_price
from pricing import BULK_DISCOUNT, BULK_MIN_ITEMS, order_total


def receipt(sku: str, quantity: int) -> list[str]:
    """The receipt's lines: the items, the bulk discount if it applies, and the total."""
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    price = unit_price(sku)
    lines = [f"{quantity} x {sku} @ ${price:.2f}"]
    if quantity >= BULK_MIN_ITEMS:
        lines.append(f"bulk discount: {BULK_DISCOUNT:.0%} off")
    lines.append(f"total: ${order_total(price, quantity):.2f}")
    return lines
