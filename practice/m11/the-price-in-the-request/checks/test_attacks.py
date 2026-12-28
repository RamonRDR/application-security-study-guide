import pytest


def test_the_price_of_the_request_does_not_change_the_total(ask):
    assert ask(("P-200", 1, 1)).json() == {"total": 18900}


@pytest.mark.parametrize("quantity", [-1, 0])
def test_a_quantity_below_one_is_refused(ask, quantity):
    assert ask(("P-200", 1, 18900), ("P-100", quantity, 1290)).status_code == 422


def test_more_than_a_hundred_units_are_refused(ask):
    assert ask(("P-100", 101, 1290)).status_code == 422
