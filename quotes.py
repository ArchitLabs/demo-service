"""Quotes: what an order of one SKU costs."""
from catalog import PRICES, unit_price
from pricing import order_total


def quote(sku: str, quantity: int) -> float:
    """The price of `quantity` items of one SKU, discount included."""
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    if sku not in PRICES:
        raise ValueError(f"unknown SKU: {sku!r}")
    return order_total(unit_price(sku), quantity)
