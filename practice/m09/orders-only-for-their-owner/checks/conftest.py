import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def people(tmp_path):
    app = create_app(tmp_path)

    def enter(name):
        return TestClient(app, base_url="http://127.0.0.1", headers={"Authorization": "Bearer practice-" + name})

    return {name: enter(name) for name in ("ines", "tomas", "rita", "nobody")}
