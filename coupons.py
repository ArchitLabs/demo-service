"""Coupons: what an order costs after a coupon code."""

COUPONS = {"SAVE10": 0.10, "SAVE25": 0.25}   # each code takes this share off the total
COUPON_MIN = 20.00                            # coupons apply to orders of $20.00 or more


def apply_coupon(total: float, code: str) -> float:
    """The order's total after the coupon `code`, rounded to cents."""
    if total < 0:
        raise ValueError("total must not be negative")
    code = code.upper()
    if code not in COUPONS:
        raise ValueError(f"unknown coupon code: {code}")
    rate = COUPONS[code]
    if total >= COUPON_MIN:
        return round(total * (1 - rate), 2)
    return total
