"""Some requests are given to the service piece by piece, because the order of the pieces is what the test is about."""
import asyncio
from urllib.parse import urlencode

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

PDF = b"%PDF-1.7 practice"
PNG = b"\x89PNG\r\n\x1a\n practice"
JPEG = b"\xff\xd8\xff\xe0 practice"
GONE = object()


class Office:
    def __init__(self, folder):
        self.folder = folder
        self.app = create_app(folder, largest=1000, most=4, space=2500)

    def web(self, name="ines"):
        return TestClient(self.app, base_url="http://127.0.0.1", headers={"Authorization": "Bearer practice-" + name},
                          raise_server_exceptions=False)

    def send(self, name="invoice.pdf", content=PDF, person="ines"):
        return self.web(person).post("/documents", params={"name": name}, content=content)

    def files(self):
        """Everything on disk that is not the database."""
        return sorted(path for path in self.folder.rglob("*") if path.is_file() and not path.name.startswith("documents.db"))

    async def send_pieces(self, pieces, name="invoice.pdf"):
        """Send a document in pieces and without its size. Return the status and how many pieces the service took."""
        taken, status = 0, []

        async def receive():
            nonlocal taken
            piece = pieces[taken] if taken < len(pieces) else b""
            taken += 1
            if callable(piece):
                piece = await piece()
            if piece is GONE:
                return {"type": "http.disconnect"}
            return {"type": "http.request", "body": piece, "more_body": taken < len(pieces)}

        async def send(message):
            if message["type"] == "http.response.start":
                status.append(message["status"])

        scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": "POST", "scheme": "http",
                 "path": "/documents", "raw_path": b"/documents", "root_path": "", "query_string": urlencode({"name": name}).encode(),
                 "headers": [(b"host", b"127.0.0.1"), (b"authorization", b"Bearer practice-ines")],
                 "client": ("127.0.0.1", 50000), "server": ("127.0.0.1", 8010), "state": {}}
        try:
            await self.app(scope, receive, send)
        except Exception:
            status.append("exception")
        return status[0] if status else None, taken

    def run(self, pieces, **names):
        return asyncio.run(self.send_pieces(pieces, **names))


@pytest.fixture
def office(tmp_path):
    return Office(tmp_path / "data")


@pytest.fixture
def content():
    return {"pdf": PDF, "png": PNG, "jpeg": JPEG, "gone": GONE}
