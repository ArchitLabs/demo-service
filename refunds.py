"""Refunds: what a customer gets back for the items they return."""

from pricing import order_total


def refund(unit_price: float, quantity: int, returned: int) -> float:
    """The refund for `returned` of an order's `quantity` items, rounded to cents: what was paid for them."""
    if not 0 < returned <= quantity:
        raise ValueError("returned must be between 1 and the order's quantity")
    return round(unit_price * returned, 2)
