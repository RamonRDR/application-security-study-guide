import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

OLD, NEW = "practice-old-" + "a" * 32, "practice-new-" + "b" * 32


class Theater:
    """The service, with a clock that the test moves, and a payment company that signs."""

    def __init__(self, folder, keys=(OLD,)):
        self.folder, self.time = folder, 1_790_000_000
        self.restart(*keys)

    def restart(self, *keys):
        app = create_app(self.folder, list(keys), clock=lambda: self.time, wait=0.1)
        self.web = TestClient(app, base_url="http://127.0.0.1", raise_server_exceptions=False)

    def body(self, id="n-1", payment="P-1", sequence=1, status="partial", amount=1000, **more):
        # Spaces and order as another program would write them.
        return json.dumps({"payment": payment, "id": id, "amount": amount, "status": status, "sequence": sequence, **more},
                          separators=(",", " : ")).encode()

    def post(self, body, key=OLD, age=0, headers=None):
        moment = str(self.time - age)
        signature = hmac.new(key.encode(), moment.encode() + b"." + body, hashlib.sha256).hexdigest()
        headers = {"Notice-Time": moment, "Notice-Signature": signature, "Content-Type": "application/json", **(headers or {})}
        return self.web.post("/notices", content=body, headers={name: value for name, value in headers.items() if value is not None})

    def notice(self, key=OLD, age=0, **fields):
        return self.post(self.body(**fields), key, age).status_code

    def payment(self, name="P-1"):
        found = self.web.get("/payments/" + name).json()
        return found["status"], found["received"]


@pytest.fixture
def theater(tmp_path):
    theater = Theater(tmp_path)
    assert theater.web.put("/payments/P-1").status_code == 204
    return theater


@pytest.fixture
def keys():
    return OLD, NEW
