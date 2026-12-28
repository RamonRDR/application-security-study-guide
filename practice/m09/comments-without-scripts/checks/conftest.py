"""The page is read as a browser reads it: elements, attributes and texts, not letters."""
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

EMPTY = {"br", "hr", "img", "input", "link", "meta", "base"}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.elements, self.open = [], []  # each element is [name, attributes, text inside it]
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attributes):
        element = [tag, {name: value or "" for name, value in attributes}, ""]
        self.elements.append(element)
        if tag not in EMPTY:
            self.open.append(element)

    def handle_endtag(self, tag):
        while any(element[0] == tag for element in self.open) and self.open.pop()[0] != tag:
            pass

    def handle_data(self, data):
        for element in self.open:
            element[2] += data

    def all(self, tag, css=None):
        return [element for element in self.elements if element[0] == tag and css in (None, element[1].get("class"))]


@pytest.fixture
def client():
    with TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        yield TestClient(create_app(Path(folder)), base_url="http://127.0.0.1", raise_server_exceptions=False)


@pytest.fixture
def page(client):
    return lambda: Page(client.get("/").text)


@pytest.fixture
def send(client):
    def comment(author="Lia", text="Good trail", link=""):
        return client.post("/comments", data={"author": author, "text": text, "link": link}, follow_redirects=False).status_code

    return comment
