import pytest

from invoices import invoice_total


def test_invoice_total_adds_every_line():
    assert invoice_total([(12_500, 2), (4_999, 1)]) == 29_999


def test_invoice_total_rejects_zero_quantity():
    with pytest.raises(ValueError):
        invoice_total([(12_500, 0)])
