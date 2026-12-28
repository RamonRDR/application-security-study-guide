import base64
import hmac
import json
import secrets
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx2 import Response

from app import clock, passwords, settings
from app.forms import token_of
from app.main import create_app
from app.sessions import COOKIE

HERE = ("127.0.0.1", 50000)
# Made for each run of the tests, so there is no key to copy.
FEED_KEY = secrets.token_urlsafe(32)
CARRIER_KEY = secrets.token_urlsafe(32)


def signed(notice: object, identifier: str = "notice-1", key: str = CARRIER_KEY, moment: int | None = None) -> dict[str, Any]:
    """What the carrier sends. It has its own code, so a mistake in the portal is not repeated here."""
    body, when = json.dumps(notice).encode(), str(clock.now() if moment is None else moment)
    seal = base64.b64encode(hmac.digest(key.encode(), f"{identifier}.{when}.".encode() + body, "sha256")).decode()
    return {"content": body, "headers": {
        "webhook-id": identifier, "webhook-timestamp": when, "webhook-signature": "v1," + seal}}


class Browser(TestClient):
    """Like a person who uses the pages: every form has the token of the session."""

    def request(self, method: str, url: Any, *, data: Any = None, **rest: Any) -> Response:
        if method == "POST":
            data = {"form_token": token_of(self.cookies.get(COOKIE) or ""), **(data or {})}
        return super().request(method, url, data=data, **rest)


@pytest.fixture
def feed_key() -> str:
    return FEED_KEY


@pytest.fixture
def carrier_notice() -> Callable[..., dict[str, Any]]:
    return signed


@pytest.fixture
def portal(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    monkeypatch.setenv(settings.DATA, str(tmp_path))
    monkeypatch.setenv(settings.FEED_KEYS, FEED_KEY)
    monkeypatch.setenv(settings.CARRIER_KEYS, CARRIER_KEY)
    # The tests log in hundreds of times, so they use the same algorithm with less work.
    monkeypatch.setattr(passwords, "COST", 4)
    monkeypatch.setattr(passwords, "NOBODY", passwords.hash_password("nobody"))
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
