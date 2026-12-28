def test_two_orders_at_the_same_moment_do_not_share_a_coupon(shop):
    assert shop.two_at_once("WELCOME", "WELCOME") == [201, 409]


def test_an_order_that_was_refused_is_not_saved(shop):
    shop.two_at_once("WELCOME", "WELCOME")
    assert [order["coupon"] for order in shop.client.get("/orders").json()] == ["WELCOME"]


def test_a_used_coupon_is_refused_later(shop):
    assert shop.order("First", "WELCOME").status_code == 201
    assert shop.order("Second", "WELCOME").status_code == 409


def test_an_unknown_coupon_is_refused(shop):
    assert shop.order("First", "NOTHING").status_code == 409
