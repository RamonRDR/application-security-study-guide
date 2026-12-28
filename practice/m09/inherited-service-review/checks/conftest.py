import pytest
from fastapi.testclient import TestClient

from app.main import create_app

PASSWORDS = {"ines": "lamp near window", "tomas": "chair with wheels", "rita": "keys of the house"}


@pytest.fixture
def web(tmp_path):
    """A visitor on this machine, with the headers that the test wants."""
    app = create_app(tmp_path)
    return lambda **headers: TestClient(app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000), raise_server_exceptions=False,
                                        headers={name.replace("_", "-"): value for name, value in headers.items()})


@pytest.fixture
def people(web):
    def enter(name):
        answer = web().post("/login", json={"name": name, "password": PASSWORDS[name]})
        assert answer.status_code == 200
        return web(Authorization="Bearer " + answer.json()["token"])

    return {name: enter(name) for name in PASSWORDS}
