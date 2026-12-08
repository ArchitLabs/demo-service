"""Quotes: what an order of one SKU costs."""
from catalog import unit_price
from pricing import order_total


def quote(sku: str, quantity: int) -> float:
    """The price of `quantity` items of one SKU, discount included."""
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    try:
        price = unit_price(sku)
    except KeyError:
        raise ValueError(f"unknown SKU: {sku}") from None
    return order_total(price, quantity)
