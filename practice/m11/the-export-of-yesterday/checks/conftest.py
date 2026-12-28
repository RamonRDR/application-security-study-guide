import pytest
from fastapi.testclient import TestClient

from app.main import create_app


class Company:
    def __init__(self):
        lines = []
        self.app = create_app(lines.append)
        self.client = TestClient(self.app, base_url="http://127.0.0.1")
        self.tokens = dict(line.split(": ") for line in lines)

    def ask(self, person, method, path, **data):
        return self.client.request(method, path, headers={"authorization": "Bearer " + self.tokens[person]}, json=data or None)

    def export(self, person, project="bridge"):
        answer = self.ask(person, "POST", f"/projects/{project}/exports")
        assert answer.status_code == 202
        return "/exports/" + answer.json()["id"]

    def ready(self, person):
        path = self.export(person)
        self.app.state.prepare()
        return path

    def file(self, person, path):
        return self.ask(person, "GET", path + "/file")

    def role(self, person, role):
        assert self.ask("helena", "PUT", f"/projects/bridge/members/{person}", role=role).status_code == 200

    def remove(self, person):
        assert self.ask("helena", "DELETE", f"/projects/bridge/members/{person}").status_code == 204


@pytest.fixture
def company():
    return Company()
