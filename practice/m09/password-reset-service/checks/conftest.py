import json

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

OLD = {"ines": "violin on sunday", "tomas": "drums at midnight"}


class School:
    """The service with a clock that the test moves, and the practice outbox."""

    def __init__(self, folder):
        self.folder, self.time = folder, 1_790_000_000.0
        self.app = create_app(folder, clock=lambda: self.time, cost=2)
        self.web = self.from_address("192.0.2.10")

    def from_address(self, address):
        return TestClient(self.app, base_url="http://127.0.0.1", client=(address, 50000), raise_server_exceptions=False)

    def messages(self, name, kind):
        file = self.folder / "outbox.jsonl"
        lines = file.read_text(encoding="utf-8").splitlines() if file.exists() else []
        return [message for message in map(json.loads, lines) if (message["to"], message["kind"]) == (name, kind)]

    def ask(self, name):
        return self.web.post("/reset/request", json={"name": name})

    def link(self, name="ines"):
        """Ask for a link and return the token that arrived."""
        assert self.ask(name).status_code == 202
        return self.tokens(name)[-1]

    def tokens(self, name="ines"):
        return [message["link"].split("#")[1] for message in self.messages(name, "reset")]

    def confirm(self, token, web=None):
        return (web or self.web).post("/reset/confirm", json={"token": token}).status_code

    def change(self, token, password="new strings for ines", web=None):
        return (web or self.web).post("/reset/password", json={"token": token, "password": password}).status_code

    def login(self, name, password=None):
        return self.web.post("/login", json={"name": name, "password": password or OLD[name]})

    def session(self, name):
        headers = {"Authorization": "Bearer " + self.login(name).json()["session"]}
        return lambda: self.web.get("/me", headers=headers).status_code


@pytest.fixture
def school(tmp_path):
    return School(tmp_path)
