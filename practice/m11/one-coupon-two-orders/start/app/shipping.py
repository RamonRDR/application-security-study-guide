"""The price of the delivery. In a real shop this asks another company. It belongs to an exercise that is wrong on purpose."""
import time


class ShippingDown(Exception):
    """The other company did not answer."""


def ask_the_carrier(city: str) -> int:
    """Takes two seconds, as a slow partner does. The city "Nowhere" shows what happens when the partner is down."""
    time.sleep(2)
    if city == "Nowhere":
        raise ShippingDown
    return 700
