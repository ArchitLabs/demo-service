import pytest

from quotes import quote


def test_one_sticker_pack_costs_its_unit_price():
    assert quote("sticker-pack", 1) == 1.25


def test_more_than_100_items_is_refused():
    with pytest.raises(ValueError):
        quote("sticker-pack", 101)
