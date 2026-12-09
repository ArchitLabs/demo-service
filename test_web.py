from web import price


def test_a_quote_names_each_part_of_the_price():
    assert price({"sku": "mug", "quantity": 3, "coupon": ""}) == {
        "sku": "mug", "quantity": 3, "coupon": None, "subtotal": 7.5, "discount": 0.0, "shipping": 4.99,
        "total": 12.49}


def test_a_coupon_comes_off_before_shipping():
    q = price({"sku": "notebook", "quantity": 8, "coupon": "save10"})
    assert (q["coupon"], q["subtotal"], q["discount"], q["shipping"], q["total"]) == ("SAVE10", 32.0, 3.2, 0.0, 28.8)
