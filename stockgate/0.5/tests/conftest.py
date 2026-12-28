from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx2 import Response

from app.forms import token_of
from app.main import create_app
from app.sessions import COOKIE

HERE = ("127.0.0.1", 50000)


class Browser(TestClient):
    """Like a person who uses the pages: every form has the token of the session."""

    def request(self, method: str, url: Any, *, data: Any = None, **rest: Any) -> Response:
        if method == "POST":
            data = {"form_token": token_of(self.cookies.get(COOKIE) or ""), **(data or {})}
        return super().request(method, url, data=data, **rest)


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
        client = Browser(portal, base_url="http://127.0.0.1", client=HERE)
        assert client.post("/login", data={"name": name, "password": f"{name}-practice"}).status_code == 200
        return client

    return enter
