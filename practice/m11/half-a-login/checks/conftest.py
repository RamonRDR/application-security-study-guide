import pytest
from fastapi.testclient import TestClient

from app.main import create_app

PASSWORDS = {"ines": "four boats at noon", "rui": "a kite over the hill", "otto": "seven slow trains"}


class Bank:
    def __init__(self):
        self.phone = {}
        self.client = TestClient(create_app(self.phone.__setitem__), base_url="http://127.0.0.1")

    def ask(self, method, path, token="", **data):
        return self.client.request(method, path, headers={"authorization": "Bearer " + token}, json=data or None)

    def first(self, person):
        answer = self.ask("POST", "/login", person=person, password=PASSWORDS[person])
        assert answer.status_code == 200
        return answer.json()

    def second(self, token, person, code=None):
        return self.ask("POST", "/login/code", token, person=person, code=code or self.phone[person])

    def wrong_code(self, person):
        return f"{(int(self.phone[person]) + 1) % 10 ** 6:06}"


@pytest.fixture
def bank():
    return Bank()
