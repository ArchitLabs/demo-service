"""Customer messages for the notify package."""
from invoices import invoice_total


def format_rupees(paise: int) -> str:
    """Rupees with two decimals: 123450 paise is "₹1,234.50"."""
    return f"₹{paise // 100:,}.{paise % 100:02d}"


def invoice_message(number: str, lines: list[tuple[int, int]]) -> str:
    """The SMS that tells a customer an invoice is ready."""
    text = f"Invoice {number} is ready: {format_rupees(invoice_total(lines))} due."
    if len(text) > 160:
        raise ValueError("message is longer than one SMS")
    return text
