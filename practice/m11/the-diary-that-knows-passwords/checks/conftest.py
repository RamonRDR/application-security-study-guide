import json

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

PASSWORD = "a towel and two weights"


class Gym:
    def __init__(self, folder):
        self.client, self.file = TestClient(create_app(folder), base_url="http://127.0.0.1"), folder / "requests.jsonl"

    def text(self):
        return self.file.read_text(encoding="utf-8")

    def last(self):
        return json.loads(self.text().splitlines()[-1])

    def login(self, password=PASSWORD):
        return self.client.post("/login", json={"name": "nadia", "password": password})

    def enter(self):
        token = self.login().json()["token"]
        self.client.headers["authorization"] = "Bearer " + token
        return token


@pytest.fixture
def gym(tmp_path):
    return Gym(tmp_path)
