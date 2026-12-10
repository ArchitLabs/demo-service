"""Shipping: what an order pays to ship, from its total."""

FREE_SHIPPING_FROM = 25.00   # orders of $25.00 or more ship free
FLAT_RATE = 4.99             # every other order pays this


def shipping(total: float) -> float:
    """The shipping charge for an order whose total is `total` dollars."""
    if total < 0:
        raise ValueError("total must not be negative")
    if total >= FREE_SHIPPING_FROM:
        return 0.0
    return FLAT_RATE
