"""What M07 fixed: documents, calls to other systems, signed notices, limits and what happens when a check fails."""
import http.server
import re
import socket
import sqlite3
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import closing
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app import clock, documents, limits, outgoing, sessions, settings
from app.database import connect, prepare

LogIn = Callable[[str], TestClient]
Notice = Callable[..., dict[str, Any]]
PDF = b"%PDF-1.7 practice"
DELIVERED = {"order": 1, "status": "delivered"}


def send(person: TestClient, name: str, content: bytes = PDF) -> int:
    return person.post("/orders/1/documents", files={"document": (name, content)}).status_code


# Documents


@pytest.mark.parametrize("name, content, status", [
    ("invoice.pdf", PDF, 200), ("photo.PNG", b"\x89PNG\r\n\x1a\n practice", 200), ("photo.jpeg", b"\xff\xd8\xff practice", 200),
    ("invoice.html", b"<script>practice()</script>", 415), ("invoice.pdf", b"<script>practice()</script>", 415),
    ("invoice.html", PDF, 415), ("photo.png", PDF, 415), ("empty.pdf", b"", 415), ("a" * 97 + ".pdf", PDF, 422),
])
def test_the_content_and_the_name_decide(log_in: LogIn, name: str, content: bytes, status: int) -> None:
    assert send(log_in("ana"), name, content) == status


def test_a_document_is_a_file_to_save(log_in: LogIn) -> None:
    ana = log_in("ana")
    send(ana, "invoice.pdf")
    headers = ana.get("/orders/1/document", params={"name": "invoice.pdf"}).headers
    assert headers["content-type"] == "application/pdf" and headers["x-content-type-options"] == "nosniff"
    assert headers["content-disposition"] == 'attachment; filename="invoice.pdf"'


def test_a_large_document_is_refused(portal: FastAPI, log_in: LogIn, monkeypatch: pytest.MonkeyPatch) -> None:
    ana = log_in("ana")
    monkeypatch.setattr(documents, "LARGEST", len(PDF))
    assert [send(ana, "small.pdf"), send(ana, "large.pdf", PDF + b"!")] == [200, 413]
    assert len(list((portal.state.folder / "documents").iterdir())) == 1


def test_one_name_and_a_limit_for_each_order(log_in: LogIn, monkeypatch: pytest.MonkeyPatch) -> None:
    ana = log_in("ana")
    monkeypatch.setattr(documents, "MOST", 2)
    assert [send(ana, name) for name in ("a.pdf", "a.pdf", "b.pdf", "c.pdf")] == [200, 409, 200, 409]


@pytest.mark.parametrize("name", ["../../stockgate.db", "..\\..\\stockgate.db", "/etc/hostname", "C:\\stockgate.db"])
def test_a_name_is_never_a_path(portal: FastAPI, log_in: LogIn, name: str) -> None:
    ana, folder = log_in("ana"), portal.state.folder
    send(ana, "invoice.pdf")
    send(ana, name + ".pdf")
    for text in (name, str(folder / "stockgate.db")):
        assert ana.get("/orders/1/document", params={"name": text}).status_code == 404
    files = [path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()]
    files = [file for file in files if not file.startswith("events/")]
    files.remove("stockgate.db")
    assert len(files) == 2 and all(re.fullmatch("documents/[0-9a-f]{32}", file) for file in files)


def test_old_documents_move_and_are_never_opened_as_pages(portal: FastAPI, log_in: LogIn) -> None:
    folder: Path = portal.state.folder / "documents" / "1"
    folder.mkdir()
    (folder / "invoice.pdf").write_bytes(PDF)
    (folder / "page.html").write_bytes(b"<b>old</b>")
    with closing(connect(portal.state.folder)) as db, db:
        db.execute("DROP TABLE documents")
        db.execute("DROP TABLE notices")
        db.execute("PRAGMA user_version = 5")
    prepare(portal.state.folder)
    ana = log_in("ana")
    page = ana.get("/orders/1/document", params={"name": "page.html"})
    assert page.content == b"<b>old</b>" and page.headers["content-type"] == "application/octet-stream"
    assert ana.get("/orders/1/document", params={"name": "invoice.pdf"}).headers["content-type"] == "application/pdf"
    assert not list(folder.iterdir())


# Calls to other systems


class Carrier(http.server.ThreadingHTTPServer):
    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), CarrierPage)
        self.seen: list[str] = []


class CarrierPage(http.server.BaseHTTPRequestHandler):
    server: Carrier

    def do_GET(self) -> None:
        self.server.seen.append(self.path)
        self.send_response(302 if self.path == "/moved" else 200)
        self.send_header("Location", "/secret")
        self.end_headers()
        try:
            for _ in range(100 if self.path == "/slow" else 0):
                self.wfile.write(b".")
                time.sleep(0.05)
            self.wfile.write(b"a" * (outgoing.LARGEST + 1) if self.path == "/large" else b"The truck left on Monday")
        except OSError:
            pass

    def log_message(self, format: str, *arguments: object) -> None:
        pass


@pytest.fixture
def carrier(monkeypatch: pytest.MonkeyPatch) -> Iterator[Carrier]:
    with Carrier() as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        monkeypatch.setenv(settings.CARRIERS, f"http://127.0.0.1:{server.server_port}")
        yield server
        server.shutdown()
        thread.join()


def track(person: TestClient, address: str) -> tuple[int, str]:
    answer = person.post("/orders/1/tracking", data={"address": address})
    return answer.status_code, answer.text


def test_only_a_known_carrier_is_called(carrier: Carrier, log_in: LogIn) -> None:
    ana, port = log_in("ana"), carrier.server_port
    assert "The truck left on Monday" in track(ana, f"http://127.0.0.1:{port}/orders/1?lang=en")[1]
    others = [f"http://localhost:{port}/", f"http://127.1:{port}/", f"http://2130706433:{port}/", f"https://127.0.0.1:{port}/",
              f"http://127.0.0.1:{port}@other.example/", f"http://other.example@127.0.0.1:{port}/", "http://127.0.0.1/",
              "http://127.0.0.1:99999/", "http://[::1", "file:///etc/hostname", "not an address"]
    assert {track(ana, address) for address in others} == {(400, '{"detail":"This is not the address of a known carrier"}')}
    assert carrier.seen == ["/orders/1?lang=en"]


def test_without_the_setting_nobody_is_called(carrier: Carrier, log_in: LogIn, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(settings.CARRIERS)
    assert track(log_in("ana"), f"http://127.0.0.1:{carrier.server_port}/")[0] == 400
    assert carrier.seen == []


def test_a_redirect_and_a_large_answer_are_refused(carrier: Carrier, log_in: LogIn) -> None:
    ana, start = log_in("ana"), f"http://127.0.0.1:{carrier.server_port}"
    assert [track(ana, start + path)[0] for path in ("/moved", "/large")] == [400, 400]
    assert carrier.seen == ["/moved", "/large"]


def test_the_whole_call_has_one_limit_of_time(carrier: Carrier, log_in: LogIn, monkeypatch: pytest.MonkeyPatch) -> None:
    """Each byte arrives in time, and all of them together would take five seconds."""
    ana, start = log_in("ana"), time.monotonic()
    monkeypatch.setattr(outgoing, "SECONDS", 0.5)
    assert track(ana, f"http://127.0.0.1:{carrier.server_port}/slow")[0] == 400
    assert time.monotonic() - start < 3


@pytest.mark.parametrize("number, allowed", [
    ("93.184.215.14", True), ("127.0.0.1", False), ("10.0.0.8", False), ("192.168.0.9", False), ("169.254.169.254", False),
    ("::1", False), ("::ffff:127.0.0.1", False), ("0.0.0.0", False)])
def test_a_name_must_lead_to_the_public_internet(monkeypatch: pytest.MonkeyPatch, number: str, allowed: bool) -> None:
    """The owner of a name decides where it leads, today and tomorrow."""
    monkeypatch.setattr(socket, "getaddrinfo", lambda *_, **__: [
        (socket.AF_INET, socket.SOCK_STREAM, 0, "", (each, 443)) for each in ("93.184.215.14", number)])
    if allowed:
        assert outgoing.address_to_call("tracking.example", 443) == "93.184.215.14"
    else:
        with pytest.raises(outgoing.Refused):
            outgoing.address_to_call("tracking.example", 443)


def test_the_number_that_was_checked_is_the_one_called(monkeypatch: pytest.MonkeyPatch) -> None:
    called = []

    def create_connection(address: tuple[str, int], timeout: float) -> socket.socket:
        called.append(address)
        raise OSError("this test calls nobody")

    monkeypatch.setenv(settings.CARRIERS, "https://tracking.example")
    monkeypatch.setattr(outgoing, "address_to_call", lambda host, port: "93.184.215.14")
    monkeypatch.setattr(socket, "create_connection", create_connection)
    with pytest.raises(outgoing.Refused):
        outgoing.read_page("https://tracking.example/orders/1")
    assert called == [("93.184.215.14", 443)]


@pytest.mark.parametrize("address", ["http://tracking.example", "ftp://tracking.example", "tracking.example"])
def test_a_wrong_carrier_stops_the_start(monkeypatch: pytest.MonkeyPatch, address: str) -> None:
    monkeypatch.setenv(settings.CARRIERS, address)
    with pytest.raises((RuntimeError, ValueError)):
        settings.carriers()


# Notices of the carrier


def test_a_notice_is_signed_recent_and_new(visitor: TestClient, log_in: LogIn, carrier_notice: Notice) -> None:
    def deliver(notice: dict[str, Any]) -> tuple[int, str]:
        answer = visitor.post("/webhooks/deliveries", **notice)
        return answer.status_code, str(answer.json().get("status"))

    good = carrier_notice(DELIVERED)
    refused = [
        {**good, "content": good["content"].replace(b"1", b"3")},
        {**good, "headers": {**good["headers"], "webhook-id": "notice-2"}},
        {**good, "headers": {**good["headers"], "webhook-timestamp": str(clock.now() + 1)}},
        {"content": good["content"]},
        carrier_notice(DELIVERED, key="k" * 32),
        carrier_notice(DELIVERED, moment=clock.now() - 6 * 60),
        carrier_notice(DELIVERED, moment=clock.now() + 6 * 60),
        carrier_notice(DELIVERED, identifier=""),
    ]
    assert [deliver(notice)[0] for notice in refused] == [401] * 8
    assert "12000 cents, approved" in log_in("ana").get("/orders/1").text
    assert [deliver(good), deliver(good)] == [(200, "received"), (200, "already received")]
    assert "12000 cents, delivered" in log_in("ana").get("/orders/1").text


def test_a_refused_change_does_not_use_the_notice(visitor: TestClient, log_in: LogIn, carrier_notice: Notice) -> None:
    """Order 2 is not approved yet. The carrier may send the same notice again later."""
    notice = carrier_notice({"order": 2, "status": "sent"})
    assert visitor.post("/webhooks/deliveries", **notice).status_code == 409
    log_in("carla").post("/orders/2/approval", data={"price": "3500"})
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "received"}


def test_two_keys_of_the_carrier(visitor: TestClient, carrier_notice: Notice, monkeypatch: pytest.MonkeyPatch) -> None:
    old, new = "o" * 32, "n" * 32
    monkeypatch.setenv(settings.CARRIER_KEYS, f"{old},{new}")
    notices = [carrier_notice(DELIVERED, key=key) for key in (old, new)]
    assert [visitor.post("/webhooks/deliveries", **notice).status_code for notice in notices] == [200, 200]
    monkeypatch.setenv(settings.CARRIER_KEYS, "")
    assert visitor.post("/webhooks/deliveries", **notices[1]).status_code == 401


def test_a_signed_notice_still_has_to_make_sense(visitor: TestClient, carrier_notice: Notice) -> None:
    notices: list[object] = [{"order": 1}, {"order": 0, "status": "sent"}, {"order": 1, "status": "open"}, [], "text"]
    for notice in notices:
        assert visitor.post("/webhooks/deliveries", **carrier_notice(notice)).status_code == 422


# Limits


def test_a_huge_request_is_refused_before_it_fills_the_disk(
        visitor: TestClient, log_in: LogIn, monkeypatch: pytest.MonkeyPatch) -> None:
    ana = log_in("ana")
    monkeypatch.setattr(limits, "LARGEST_BODY", 5000)
    assert send(ana, "large.pdf", PDF + b"a" * 5000) == 413
    assert visitor.post("/login", data={"name": "ana", "password": "a" * 6000}).status_code == 413
    assert visitor.post("/webhooks/deliveries", content=b"a" * 6000).status_code == 413


def test_expensive_work_waits_for_its_turn(log_in: LogIn, visitor: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    ana, form = log_in("ana"), {"name": "ana", "password": "ana-practice"}
    busy = limits.Turns(places=1, seconds=0)
    monkeypatch.setattr("app.access.PASSWORDS", busy)
    monkeypatch.setattr("app.partners.OUTGOING", busy)
    with busy.one():
        answer = visitor.post("/login", data=form)
        assert (answer.status_code, answer.headers["retry-after"]) == (503, "5")
        assert track(ana, "https://tracking.example/")[0] == 503
        # Who does not need this work does not notice.
        assert ana.get("/orders").status_code == 200
    assert visitor.post("/login", data=form).status_code == 200


def test_a_slow_carrier_does_not_hold_the_database(portal: FastAPI, log_in: LogIn, monkeypatch: pytest.MonkeyPatch) -> None:
    def read_page(address: str) -> str:
        with closing(sqlite3.connect(portal.state.folder / "stockgate.db", timeout=0)) as other, other:
            other.execute("UPDATE orders SET item = 'Changed during the call' WHERE id = 2")
        return "slow"

    ana = log_in("ana")
    monkeypatch.setattr("app.partners.read_page", read_page)
    assert track(ana, "https://tracking.example/")[0] == 200
    assert "Changed during the call" in ana.get("/orders").text


def test_a_place_is_free_again_after_an_error() -> None:
    turns = limits.Turns(places=1, seconds=0)
    for _ in range(2):
        with pytest.raises(HTTPException) as error, turns.one():
            raise HTTPException(418)
        assert error.value.status_code == 418


# When a check cannot be made


def test_a_check_that_fails_never_opens_the_door(
        log_in: LogIn, carrier_notice: Notice, monkeypatch: pytest.MonkeyPatch) -> None:
    ana = log_in("ana")
    monkeypatch.setenv(settings.CARRIERS, "https://tracking.example")

    def broken(*_: object, **__: object) -> None:
        raise OSError("the check cannot be made")

    with monkeypatch.context() as change:
        change.setattr(sessions, "find_person", broken)
        assert ana.get("/orders").status_code == 500
    with monkeypatch.context() as change:
        change.setattr("app.partners.is_new", broken)
        assert ana.post("/webhooks/deliveries", **carrier_notice(DELIVERED)).status_code == 500
    with monkeypatch.context() as change:
        change.setattr(socket, "getaddrinfo", broken)
        assert track(ana, "https://tracking.example/")[0] == 400
    with monkeypatch.context() as change:
        change.setattr("app.access.check_password", broken)
        assert ana.post("/login", data={"name": "bruno", "password": "bruno-practice"}).status_code == 500
    assert "12000 cents, approved" in ana.get("/orders/1").text and "Vale Verde" not in ana.get("/orders").text
