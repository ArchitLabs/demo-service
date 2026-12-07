"""Invoices: the saved invoice a customer opens from the link on their order page."""
from pathlib import Path

INVOICE_DIR = Path(__file__).resolve().parent / "invoices"


def invoice_text(name: str) -> str:
    """The text of a saved invoice, by the file name in the customer's link (?invoice=INV-1001.txt)."""
    return (INVOICE_DIR / name).read_text()
