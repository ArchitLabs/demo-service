"""Quotes: what an order of one SKU costs."""
from catalog import unit_price
from pricing import order_total

MAX_ITEMS = 100        # the most items one order may have


def quote(sku: str, quantity: int) -> float:
    """The price of `quantity` items of one SKU, discount included."""
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    if quantity >= MAX_ITEMS:
        raise ValueError(f"at most {MAX_ITEMS} items per order")
    return order_total(unit_price(sku), quantity)
