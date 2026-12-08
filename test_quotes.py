from quotes import quote


def test_one_sticker_pack_costs_its_unit_price():
    assert quote("sticker-pack", 1) == 1.25
