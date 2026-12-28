"""The fixture of your tests. This file belongs to an exercise that is wrong on purpose."""
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    # A flaw may break the query. The test then receives 500, as a visitor does, and not an exception.
    return TestClient(create_app(tmp_path), base_url="http://127.0.0.1", raise_server_exceptions=False)
