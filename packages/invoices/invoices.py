"""Invoice totals for the invoices package. Amounts are whole paise (int)."""


def invoice_total(lines: list[tuple[int, int]]) -> int:
    """The total of an invoice's lines, each (unit price in paise, quantity)."""
    total = 0
    for price, qty in lines:
        if qty < 1:
            raise ValueError("quantity must be at least 1")
        total += price * qty
    return total
