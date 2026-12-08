import pytest

from catalog import unit_price


def test_a_known_sku_has_its_unit_price():
    assert unit_price("notebook") == 4.00


def test_an_unknown_sku_raises_key_error():
    with pytest.raises(KeyError):
        unit_price("stapler")
