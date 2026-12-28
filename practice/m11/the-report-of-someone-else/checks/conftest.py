import pytest
from fastapi.testclient import TestClient

from app.main import create_app


class School:
    def __init__(self):
        self.calculated, lines = [], []
        self.client = TestClient(create_app(self.calculated.append, lines.append), base_url="http://127.0.0.1")
        self.tokens = dict(line.split(": ") for line in lines)

    def ask(self, method, path, person=None, **data):
        headers = {"authorization": "Bearer " + self.tokens[person]} if person else {}
        return self.client.request(method, path, headers=headers, **data)

    def report(self, person, term=1):
        return self.ask("GET", f"/reports/{term}", person)

    def mark(self, student, mark, term=1, person="teacher"):
        return self.ask("POST", "/marks", person, json={"student": student, "term": term, "mark": mark})


@pytest.fixture
def school():
    school = School()
    school.mark("lucia", 9)
    school.mark("pavel", 4)
    return school
