"""What the portal must keep doing in every stage. These tests say nothing about its flaws."""
import http.server
import threading
from collections.abc import Callable, Iterator
from pathlib import PureWindowsPath

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import __version__
from app.orders import only_name

LogIn = Callable[[str], TestClient]


def test_health_reports_the_version(visitor: TestClient) -> None:
    assert visitor.get("/health").json() == {"status": "ok", "version": __version__}


@pytest.mark.parametrize("client, address", [
    (("192.0.2.10", 50000), "http://127.0.0.1"),
    (("127.0.0.1", 50000), "http://portal.example"),
])
def test_other_machines_and_names_are_refused(portal: FastAPI, client: tuple[str, int], address: str) -> None:
    assert TestClient(portal, base_url=address, client=client).get("/health").status_code == 403


@pytest.mark.parametrize("address", ["/orders", "/orders/1", "/profile", "/mail", "/staff/people"])
def test_pages_need_a_login(visitor: TestClient, address: str) -> None:
    assert visitor.get(address).status_code == 401


def test_wrong_password_is_refused(visitor: TestClient) -> None:
    assert visitor.post("/login", data={"name": "ana", "password": "wrong"}).status_code == 401


def test_each_company_sees_its_list(log_in: LogIn) -> None:
    page = log_in("ana").get("/orders").text
    assert "Paper boxes" in page and "Wooden pallets" not in page
    page = log_in("carla").get("/orders").text
    assert "Paper boxes" in page and "Wooden pallets" in page


def test_search(log_in: LogIn) -> None:
    page = log_in("ana").get("/orders", params={"search": "tape"}).text
    assert "Packing tape" in page and "Paper boxes" not in page


def test_unknown_order(log_in: LogIn) -> None:
    assert log_in("ana").get("/orders/999").status_code == 404


def test_comment(log_in: LogIn) -> None:
    ana = log_in("ana")
    assert "ana: On its way" in ana.post("/orders/1/comments", data={"text": "On its way"}).text


def test_price_of_an_open_order(log_in: LogIn) -> None:
    ana = log_in("ana")
    assert "3700 cents" in ana.post("/orders/2/price", data={"price": "3700"}).text
    assert ana.post("/orders/2/price", data={"price": "-1"}).status_code == 422


def test_document(log_in: LogIn) -> None:
    ana = log_in("ana")
    page = ana.post("/orders/1/documents", files={"document": ("invoice.pdf", b"%PDF-1.7 practice")}).text
    assert "invoice.pdf" in page
    assert ana.get("/orders/1/document", params={"name": "invoice.pdf"}).content == b"%PDF-1.7 practice"
    assert ana.get("/orders/1/document", params={"name": "other.pdf"}).status_code == 404


@pytest.mark.parametrize("name", ["../../outside.txt", "..\\..\\outside.txt", "/outside.txt", "C:outside.txt", "C:\\outside.txt"])
def test_a_document_stays_in_its_folder(portal: FastAPI, log_in: LogIn, name: str) -> None:
    log_in("ana").post("/orders/1/documents", files={"document": (name, b"practice")})
    files = [path.relative_to(portal.state.folder) for path in portal.state.folder.rglob("*.txt")]
    assert [path.as_posix() for path in files] == ["documents/1/outside.txt"]


@pytest.mark.parametrize("name", ["C:outside.txt", "C:\\outside.txt", "C:", "..", "a/..", "C:..", "note.txt:hidden"])
def test_a_name_never_leaves_the_folder_on_windows(name: str) -> None:
    folder = PureWindowsPath("D:/practice/documents/1")
    path = folder / only_name(name)
    assert path.parent == folder
    assert ":" not in path.name and path.name not in ("", "..")


def test_the_greeting_cannot_reach_the_machine(log_in: LogIn) -> None:
    ana = log_in("ana")
    ana.post("/profile", data={"greeting": "{{ company.__class__.__mro__ }}"})
    assert "&lt;class" not in ana.get("/profile").text


def test_profile(log_in: LogIn) -> None:
    ana = log_in("ana")
    assert "Hello, Serra Azul!" in ana.get("/profile").text
    page = ana.post("/profile", data={"phone": "555-0199", "greeting": "Welcome, {{ company }}"}).text
    assert "555-0199" in page and "Welcome, Serra Azul" in page


def test_staff_sees_the_people(log_in: LogIn) -> None:
    assert "Vale Verde" in log_in("carla").get("/staff/people").text


def test_password_reset(visitor: TestClient, log_in: LogIn) -> None:
    ana = log_in("ana")
    visitor.post("/forgot", data={"name": "ana"})
    code = ana.get("/mail").text.split("Your reset code is ")[1].split("<")[0]
    assert visitor.post("/reset", data={"code": code, "password": "a new password"}).status_code == 200
    assert visitor.post("/login", data={"name": "ana", "password": "ana-practice"}).status_code == 401
    assert visitor.post("/login", data={"name": "ana", "password": "a new password"}).status_code == 200


def test_unknown_name_gets_the_same_page(visitor: TestClient) -> None:
    assert visitor.post("/forgot", data={"name": "nobody"}).text == visitor.post("/forgot", data={"name": "ana"}).text


def test_logout(log_in: LogIn) -> None:
    ana = log_in("ana")
    assert ana.post("/logout").status_code == 200
    assert ana.get("/orders").status_code == 401


def test_the_feed_needs_its_key(visitor: TestClient) -> None:
    assert visitor.get("/feed/orders").status_code == 401
    assert len(visitor.get("/feed/orders", headers={"X-Feed-Key": "practice-feed-key"}).json()) == 4


def test_the_carrier_changes_the_status(visitor: TestClient, log_in: LogIn) -> None:
    assert visitor.post("/webhooks/deliveries", json={"order": 1, "status": "delivered"}).status_code == 200
    assert "delivered" in log_in("ana").get("/orders/1").text


class Carrier(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"The truck left on Monday")

    def log_message(self, format: str, *arguments: object) -> None:
        pass


@pytest.fixture
def carrier() -> Iterator[str]:
    with http.server.HTTPServer(("127.0.0.1", 0), Carrier) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        yield f"http://127.0.0.1:{server.server_port}/"
        server.shutdown()
        thread.join()


def test_tracking(log_in: LogIn, carrier: str) -> None:
    ana = log_in("ana")
    assert "The truck left on Monday" in ana.post("/orders/1/tracking", data={"address": carrier}).text
    assert ana.post("/orders/1/tracking", data={"address": "not an address"}).status_code == 400
