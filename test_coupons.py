import pytest

from coupons import apply_coupon


def test_save10_takes_ten_percent_off():
    assert apply_coupon(50.00, "SAVE10") == 45.00


def test_an_order_of_exactly_20_dollars_gets_the_coupon():
    assert apply_coupon(20.00, "SAVE25") == 15.00


def test_an_order_under_20_dollars_pays_full_price():
    assert apply_coupon(19.99, "SAVE10") == 19.99


def test_an_unknown_code_is_refused():
    with pytest.raises(ValueError):
        apply_coupon(50.00, "FREE")


def test_a_negative_total_is_refused():
    with pytest.raises(ValueError):
        apply_coupon(-1.00, "SAVE10")


def test_a_coupon_code_in_lower_case_still_applies():
    assert apply_coupon(40.00, "save10") == 36.00
