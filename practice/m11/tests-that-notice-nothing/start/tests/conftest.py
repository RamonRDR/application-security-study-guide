"""The client of the tests. This file belongs to an exercise that is wrong on purpose."""
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def ask():
    """ask("carl", "GET", "/animals/1") sends a request as this person. None sends it without a login."""
    client = TestClient(create_app(), base_url="http://127.0.0.1")

    def send(person, method, path, **values):
        headers = {"authorization": "Bearer " + person} if person else {}
        return client.request(method, path, headers=headers, json=values or None)

    return send
