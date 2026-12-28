from urllib.parse import urljoin, urlsplit

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

SITE = "http://127.0.0.1"


@pytest.fixture
def reader():
    return TestClient(create_app(), base_url=SITE, follow_redirects=False)


@pytest.fixture
def host_after():
    """The host that a browser visits after this answer. A browser reads "\\" as "/" and leaves out tabs and line breaks."""
    def host(answer):
        assert answer.status_code == 303
        address = answer.headers["location"].strip()
        for ignored in "\t\r\n":
            address = address.replace(ignored, "")
        return urlsplit(urljoin(SITE + "/login", address.replace("\\", "/"))).netloc

    return host
