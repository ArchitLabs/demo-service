"""Order pricing: the bulk discount."""

BULK_MIN_ITEMS = 10    # orders of this many items or more get the bulk discount
BULK_DISCOUNT = 0.10   # 10% off the whole order


def order_total(unit_price: float, quantity: int) -> float:
    """The order's total in dollars, with the bulk discount applied."""
    total = unit_price * quantity
    if quantity >= BULK_MIN_ITEMS:
        total *= 1 - BULK_DISCOUNT
    return round(total, 2)
