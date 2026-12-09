from notify import format_rupees, invoice_message


def test_format_rupees_shows_two_decimals():
    assert format_rupees(123_450) == "₹1,234.50"


def test_invoice_message_names_the_total():
    assert invoice_message("INV-7", [(12_500, 2)]) == "Invoice INV-7 is ready: ₹250.00 due."
