import threading

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.shipping import ShippingDown


class Shop:
    """The test decides what happens while the first order waits for the price of the delivery."""

    def __init__(self, folder):
        self.client = TestClient(create_app(folder, self.shipping), base_url="http://127.0.0.1")
        self.meanwhile, self.other, self.waited, self.down = None, None, False, False

    def shipping(self, city):
        action, self.meanwhile = self.meanwhile, None
        if action:
            self.other = threading.Thread(target=action)
            self.other.start()
            self.other.join(3)
            self.waited = self.other.is_alive()
        if self.down:
            raise ShippingDown
        return 700

    def order(self, person, coupon=None):
        return self.client.post("/orders", json={"person": person, "city": "Leeds", "coupon": coupon})

    def two_at_once(self, *coupons):
        """The second order begins and ends while the first one waits."""
        second = []
        self.meanwhile = lambda: second.append(self.order("Second", coupons[1]).status_code)
        first = self.order("First", coupons[0]).status_code
        if self.other:
            self.other.join()
        return sorted([first, *second])


@pytest.fixture
def shop(tmp_path):
    return Shop(tmp_path)
