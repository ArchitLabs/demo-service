import pytest

from pricing import order_total
from refunds import refund


def test_returning_part_of_a_small_order_refunds_its_price():
    assert refund(4.00, 5, 2) == 8.00


def test_returning_part_of_a_bulk_order_refunds_what_was_paid():
    # 10 items at $4.00 cost $36.00 with the bulk discount, so each one was paid $3.60
    assert refund(4.00, 10, 2) == 7.20


def test_returning_everything_refunds_the_whole_order():
    assert refund(3.25, 12, 12) == order_total(3.25, 12)


def test_returning_nothing_is_refused():
    with pytest.raises(ValueError):
        refund(4.00, 5, 0)
