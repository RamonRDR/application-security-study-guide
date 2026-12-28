import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path), base_url="http://127.0.0.1", raise_server_exceptions=False)


@pytest.fixture
def names(client):
    def search(**choices):
        answer = client.get("/plants", params=choices)
        assert answer.status_code == 200, choices
        return [plant["name"] for plant in answer.json()]

    return search


@pytest.fixture
def count(client):
    def search(**choices):
        answer = client.get("/plants/count", params=choices)
        assert answer.status_code == 200, choices
        return answer.json()["count"]

    return search
