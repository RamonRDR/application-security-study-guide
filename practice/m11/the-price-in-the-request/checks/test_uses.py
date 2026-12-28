def test_the_total_of_an_honest_request(ask):
    assert ask(("P-100", 2, 1290), ("P-300", 1, 2450)).json() == {"total": 5030}


def test_a_hundred_units_are_accepted(ask):
    assert ask(("P-100", 100, 1290)).json() == {"total": 129000}


def test_an_unknown_product_is_refused(ask):
    assert ask(("P-999", 1, 100)).status_code == 422
