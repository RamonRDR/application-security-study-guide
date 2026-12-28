import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import contain, database
from app.main import create_app

PROJECT = Path(__file__).parent.parent


class Club:
    """The service with the copy of the data. The sessions and keys of the copy have texts for practice."""

    def __init__(self, folder):
        self.folder, self.app = folder, create_app(folder)

    def session(self, name):
        return TestClient(self.app, base_url="http://127.0.0.1", headers={"Authorization": "Bearer practice-" + name})

    def key(self, name):
        return TestClient(self.app, base_url="http://127.0.0.1", headers={"X-Key": "practice-" + name})

    def open(self):
        """Which sessions and keys of the copy still enter."""
        found = [name for name in ["s0%d" % number for number in range(1, 10)] if self.session(name).get("/me").status_code == 200]
        return found + [name for name in ("k1", "k2", "k3", "k4") if self.key(name).get("/me").status_code == 200]

    def contain(self, *names):
        return contain.main([str(self.folder), *names])

    def rows(self, table):
        db = database.connect(self.folder)
        try:
            return [dict(row) for row in db.execute("SELECT * FROM %s" % table)]
        finally:
            db.close()

    def events(self):
        return [json.loads(line) for line in (self.folder / "events.jsonl").read_text(encoding="utf-8").splitlines()]


@pytest.fixture
def club(tmp_path):
    return Club(tmp_path)


@pytest.fixture
def timeline():
    return json.loads((PROJECT / "timeline.json").read_text(encoding="utf-8"))
