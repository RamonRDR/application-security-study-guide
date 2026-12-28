import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


class Office:
    def __init__(self):
        self.client = TestClient(create_app(), base_url="http://127.0.0.1")

    def enroll(self, name="Lena", phone="555 0100", note="", hours=0):
        answer = self.client.post("/volunteers", json={"name": name, "phone": phone, "note": note, "hours": hours})
        assert answer.status_code == 201

    def rows(self):
        """The cells as a spreadsheet separates them, without the line of the titles."""
        return list(csv.reader(io.StringIO(self.client.get("/volunteers.csv").text, newline="")))[1:]


@pytest.fixture
def office():
    return Office()
