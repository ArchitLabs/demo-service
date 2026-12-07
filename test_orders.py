import pytest

from invoices import invoice_text
from quotes import quote
from receipt import receipt


def test_small_order_pays_full_price():
    assert quote("mug", 4) == 10.00


def test_bulk_discount_starts_at_ten_items():
    assert quote("mug", 10) == 22.50


def test_large_order_gets_bulk_discount():
    assert quote("notebook", 12) == 43.20


def test_quantity_must_be_positive():
    with pytest.raises(ValueError):
        quote("mug", 0)


def test_receipt_shows_the_bulk_discount_and_the_total():
    assert receipt("mug", 10) == ["10 x mug @ $2.50", "bulk discount: 10% off", "total: $22.50"]


def test_invoice_text_reads_a_saved_invoice():
    assert invoice_text("INV-1001.txt").splitlines()[-1] == "total: $10.00"
