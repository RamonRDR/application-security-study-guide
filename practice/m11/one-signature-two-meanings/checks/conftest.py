from urllib.parse import parse_qsl, urlsplit

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


class Theater:
    def __init__(self):
        self.client = TestClient(create_app(b"only for this test"), base_url="http://127.0.0.1")

    def link(self, path, **values):
        answer = self.client.post(path, json=values)
        assert answer.status_code == 201
        return answer.json()["link"]

    def opened(self, link):
        return self.client.get(link)

    def changed(self, link, path=None, **values):
        """Open the same link with other values and the same signature. A value None is left out."""
        parts = urlsplit(link)
        query = {**dict(parse_qsl(parts.query, keep_blank_values=True)), **values}
        return self.client.get(path or parts.path, params={name: value for name, value in query.items() if value is not None})


@pytest.fixture
def theater():
    return Theater()
