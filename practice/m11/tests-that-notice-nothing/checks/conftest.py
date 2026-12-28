import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def ask():
    client = TestClient(create_app(), base_url="http://127.0.0.1")

    def send(person, method, path, **values):
        headers = {"authorization": "Bearer " + person} if person else {}
        return client.request(method, path, headers=headers, json=values or None)

    return send
