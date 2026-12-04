"""The product catalog: unit prices in dollars, by SKU."""

PRICES = {
    "mug": 2.50,
    "notebook": 4.00,
    "sticker-pack": 1.25,
}


def unit_price(sku: str) -> float:
    """The unit price of one SKU; an unknown SKU raises KeyError."""
    return PRICES[sku]
