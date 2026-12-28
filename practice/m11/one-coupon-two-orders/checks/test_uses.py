def test_the_total_with_and_without_a_coupon(shop):
    assert shop.order("First", "WELCOME").json()["total"] == 2100
    assert shop.order("Second").json()["total"] == 3100


def test_two_orders_at_the_same_moment_with_different_coupons(shop):
    assert shop.two_at_once("WELCOME", "THANKS") == [201, 201]


def test_two_orders_at_the_same_moment_without_a_coupon(shop):
    assert shop.two_at_once(None, None) == [201, 201]


def test_an_order_does_not_wait_for_the_delivery_price_of_another(shop):
    shop.two_at_once("WELCOME", None)
    assert not shop.waited


def test_the_coupon_is_still_valid_when_the_delivery_has_no_price(shop):
    shop.down = True
    assert shop.order("First", "WELCOME").status_code == 503
    shop.down = False
    assert shop.order("First", "WELCOME").status_code == 201
