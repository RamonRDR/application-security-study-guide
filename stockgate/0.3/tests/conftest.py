from collections.abc import Callable
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import create_app

HERE = ("127.0.0.1", 50000)


@pytest.fixture
def portal(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    monkeypatch.setenv("STOCKGATE_DATA", str(tmp_path))
    return create_app()


@pytest.fixture
def visitor(portal: FastAPI) -> TestClient:
    return TestClient(portal, base_url="http://127.0.0.1", client=HERE)


@pytest.fixture
def log_in(portal: FastAPI) -> Callable[[str], TestClient]:
    def enter(name: str) -> TestClient:
        client = TestClient(portal, base_url="http://127.0.0.1", client=HERE)
        assert client.post("/login", data={"name": name, "password": f"{name}-practice"}).status_code == 200
        return client

    return enter
