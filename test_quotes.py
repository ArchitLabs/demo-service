import pytest

from quotes import quote


def test_one_sticker_pack_costs_its_unit_price():
    assert quote("sticker-pack", 1) == 1.25


def test_an_unknown_sku_raises_value_error():
    with pytest.raises(ValueError):
        quote("stapler", 1)
