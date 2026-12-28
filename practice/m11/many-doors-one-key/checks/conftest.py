from datetime import UTC, datetime, timedelta

import pytest

from rule import find

DAY = datetime(2026, 12, 28, 8, tzinfo=UTC)


class Log:
    """The test writes the events in minutes, and the rule reads them."""

    def __init__(self):
        self.events = []

    def add(self, minute, event, who, address="203.0.113.80"):
        self.events.append({"at": (DAY + timedelta(minutes=minute)).isoformat(), "event": event, "who": who, "from": address})

    def refuse(self, names, start=0, step=1, address="203.0.113.80"):
        for number, name in enumerate(names):
            self.add(start + number * step, "refused", name, address)

    def alerts(self):
        return find(list(self.events))


@pytest.fixture
def log():
    return Log()
