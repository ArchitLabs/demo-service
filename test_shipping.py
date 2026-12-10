import pytest

from shipping import shipping


def test_a_large_order_ships_free():
    assert shipping(30.00) == 0.0


def test_a_small_order_pays_the_flat_rate():
    assert shipping(10.00) == 4.99


def test_a_negative_total_is_refused():
    with pytest.raises(ValueError):
        shipping(-1.00)


def test_an_order_of_exactly_25_ships_free():
    assert shipping(25.00) == 0.0


def test_an_order_just_under_25_pays_the_flat_rate():
    assert shipping(24.99) == 4.99
