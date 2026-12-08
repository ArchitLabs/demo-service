import pytest

from quotes import quote


def test_small_order_pays_full_price():
    assert quote("mug", 4) == 10.00


def test_bulk_discount_starts_at_ten_items():
    assert quote("mug", 10) == 22.50


def test_large_order_gets_bulk_discount():
    assert quote("notebook", 12) == 43.20


def test_quantity_must_be_positive():
    with pytest.raises(ValueError):
        quote("mug", 0)


def test_an_order_over_the_limit_is_refused():
    quote("mug", 100)  # exactly at the limit is allowed
    with pytest.raises(ValueError):
        quote("mug", 101)
