import pytest
from fastapi.testclient import TestClient

from app.main import create_app

PROXIES = frozenset({"192.0.2.1", "192.0.2.2"})


class Petition:
    def __init__(self):
        self.time = 1_800_000_000.0
        self.app = create_app(PROXIES, lambda: self.time)

    def ask(self, method, path, peer, *lines, **data):
        client = TestClient(self.app, base_url="http://127.0.0.1", client=(peer, 50000))
        return client.request(method, path, headers=[("X-Forwarded-For", line) for line in lines], **data)

    def address(self, peer, *lines):
        return self.ask("GET", "/address", peer, *lines).json()["address"]

    def sign(self, peer, *lines):
        return self.ask("POST", "/signatures", peer, *lines, json={"name": "Alba"}).status_code


@pytest.fixture
def petition():
    return Petition()
