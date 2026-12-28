import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def ask():
    client = TestClient(app, base_url="http://127.0.0.1")

    def quote(*lines):
        return client.post("/quotes", json={"lines": [dict(zip(("code", "quantity", "price"), line)) for line in lines]})

    return quote
