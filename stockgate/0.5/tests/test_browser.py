"""What stage 0.5 fixed: what a page runs, which forms the portal obeys and who may show its pages."""
import re
from collections.abc import Callable
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import pages
from app.forms import token_of
from app.headers import HEADERS

LogIn = Callable[[str], TestClient]
NEW = {"phone": "555-0666", "greeting": "Hello"}
PUBLIC = {"login.html", "forgot.html", "reset.html"}


# Text in a page


@pytest.mark.parametrize("text", ["<script>practice()</script>", '<img src="x" onerror="practice()">', "<b>bold</b>"])
def test_a_comment_is_text(log_in: LogIn, text: str) -> None:
    ana = log_in("ana")
    page = ana.post("/orders/1/comments", data={"text": text}).text
    assert text not in page and "&lt;" in page


def test_the_name_of_a_document_is_text(log_in: LogIn) -> None:
    # Windows accepts no < or > in the name of a file, and it accepts &.
    page = log_in("ana").post("/orders/1/documents", files={"document": ("a&lt;b.txt", b"practice")}).text
    assert "a&amp;lt;b.txt" in page and "a&lt;b.txt" not in page


def test_no_page_turns_the_escaping_off() -> None:
    folder = Path(pages.__file__).parent / "templates"
    assert not [path.name for path in folder.glob("*.html")
                if re.search(r"\|\s*safe|autoescape", path.read_text(encoding="utf-8"))]


# Forms


def test_a_form_without_the_token_changes_nothing(portal: FastAPI, log_in: LogIn) -> None:
    ana, bruno = log_in("ana"), log_in("bruno")
    another = token_of(bruno.cookies["stockgate_session"])
    for token in ("", "x", another, "ñ"):
        assert ana.post("/profile", data={**NEW, "form_token": token}).status_code == 403
    assert "555-0666" not in ana.get("/profile").text


@pytest.mark.parametrize("headers", [
    {"Origin": "https://other-site.example"}, {"Origin": "null"}, {"Origin": "http://127.0.0.1:9000"},
    {"Origin": "http://127.0.0.1.other-site.example"}, {"Sec-Fetch-Site": "cross-site"}, {"Sec-Fetch-Site": "same-site"}])
def test_a_form_of_another_site_is_refused_even_with_the_token(log_in: LogIn, headers: dict[str, str]) -> None:
    ana = log_in("ana")
    assert ana.post("/profile", data=NEW, headers=headers).status_code == 403
    assert "555-0666" not in ana.get("/profile").text


def test_nobody_logs_a_person_in_from_another_site(visitor: TestClient) -> None:
    form = {"name": "bruno", "password": "bruno-practice"}
    assert visitor.post("/login", data=form, headers={"Origin": "https://other-site.example"}).status_code == 403
    assert visitor.post("/login", data=form, headers={"Origin": "http://127.0.0.1"}).status_code == 200


def test_every_form_of_a_person_has_the_token() -> None:
    for path in (Path(pages.__file__).parent / "templates").glob("*.html"):
        for form in re.findall(r'<form method="post".*?</form>', path.read_text(encoding="utf-8"), re.DOTALL):
            assert path.name in PUBLIC or 'name="form_token" value="{{ form_token }}"' in form, path.name


def test_the_token_does_not_show_the_session(log_in: LogIn) -> None:
    ana = log_in("ana")
    page = ana.get("/profile").text
    assert token_of(ana.cookies["stockgate_session"]) in page and ana.cookies["stockgate_session"] not in page


# Headers


def test_every_answer_has_the_headers(portal: FastAPI, visitor: TestClient, log_in: LogIn) -> None:
    ana = log_in("ana")
    ana.post("/orders/1/documents", files={"document": ("note.txt", b"practice")})
    stranger = TestClient(portal, base_url="http://127.0.0.1", client=("192.0.2.10", 50000))
    answers = [visitor.get("/login"), visitor.get("/orders"), visitor.get("/nothing"), visitor.get("/health"),
               ana.get("/", follow_redirects=False), ana.get("/orders/1"), ana.get("/orders/999"),
               ana.get("/orders/1/document", params={"name": "note.txt"}), stranger.get("/health")]
    assert {answer.status_code for answer in answers} == {200, 303, 401, 403, 404}
    for answer in answers:
        assert {name: answer.headers[name] for name in HEADERS} == HEADERS


def test_https_is_remembered_only_when_it_exists(visitor: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    assert "strict-transport-security" not in visitor.get("/login").headers
    monkeypatch.setenv("STOCKGATE_HTTPS", "1")
    assert visitor.get("/login").headers["strict-transport-security"] == "max-age=31536000"
