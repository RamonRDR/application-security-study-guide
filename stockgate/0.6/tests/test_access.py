"""What stage 0.4 fixed: who may use each address, reach each order, send each field and change each state."""
import re
import secrets
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.routing import iter_route_contexts
from fastapi.testclient import TestClient

from app import policy

LogIn = Callable[[str], TestClient]
PRICE, PROFILE = {"price": "3500"}, {"phone": "555-0101", "greeting": "Hello"}
DOCUMENT = {"document": ("note.pdf", b"%PDF-1.7 practice")}
VISITOR, SUPPLIER, STAFF = "nobody", "ana", "carla"
# Written by hand, and not taken from policy.py: a copy would repeat its mistakes.
# Order 2 is open and belongs to the company of ana. 200, 404 and 422 mean that the door opened.
OPEN = {200, 404, 422}
TABLE = [
    ("GET", "/", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/health", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/login", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/login", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/forgot", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/forgot", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/reset", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/reset", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/logout", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/logout/everywhere", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/mail", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/profile", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/profile", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/second-factor", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/second-factor/start", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/second-factor/on", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/second-factor/off", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/staff/people", {VISITOR: {401}, SUPPLIER: {403}, STAFF: OPEN}),
    ("GET", "/orders", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/orders/{order_id}", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/orders/{order_id}/comments", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/orders/{order_id}/price", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: {403}}),
    ("POST", "/orders/{order_id}/approval", {VISITOR: {401}, SUPPLIER: {403}, STAFF: OPEN}),
    ("POST", "/orders/{order_id}/documents", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("GET", "/orders/{order_id}/document", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/orders/{order_id}/tracking", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    # The two systems prove themselves with something that no person has.
    ("GET", "/feed/orders", {VISITOR: {401}, SUPPLIER: {401}, STAFF: {401}}),
    ("POST", "/webhooks/deliveries", {VISITOR: {401}, SUPPLIER: {401}, STAFF: {401}}),
]


# Every role on every address


@pytest.mark.parametrize("who", [VISITOR, SUPPLIER, STAFF])
@pytest.mark.parametrize("method, path, expected", TABLE, ids=[f"{method} {path}" for method, path, _ in TABLE])
def test_every_role_on_every_address(visitor: TestClient, log_in: LogIn, method: str, path: str,
                                     expected: dict[str, set[int]], who: str) -> None:
    browser = visitor if who == VISITOR else log_in(who)
    assert browser.request(method, path.replace("{order_id}", "2")).status_code in expected[who]


def test_no_address_is_missing_from_the_table(portal: FastAPI) -> None:
    found = {(method, route.path) for route in iter_route_contexts(portal.routes) for method in route.methods or ()}
    assert found == {(method, path) for method, path, _ in TABLE}
    assert {f"{method} {path}" for method, path in found} == set(policy.RULES)


def test_an_address_without_a_rule_is_refused(portal: FastAPI, visitor: TestClient, log_in: LogIn) -> None:
    @portal.get("/new")
    def new() -> str:
        return "forgotten"

    assert visitor.get("/new").status_code == 401
    assert log_in("carla").get("/new").status_code == 403


def test_the_description_of_the_portal_is_off(visitor: TestClient) -> None:
    assert [visitor.get(path).status_code for path in ("/docs", "/redoc", "/openapi.json")] == [404] * 3


# The company


def test_an_order_of_another_company_looks_like_no_order(log_in: LogIn) -> None:
    ana, bruno = log_in("ana"), log_in("bruno")
    bruno.post("/orders/4/documents", files=DOCUMENT)
    for order in (4, 999):
        answers = [ana.get(f"/orders/{order}"), ana.post(f"/orders/{order}/comments", data={"text": "I was here"}),
                   ana.post(f"/orders/{order}/price", data={"price": "1"}),
                   ana.post(f"/orders/{order}/documents", files=DOCUMENT),
                   ana.get(f"/orders/{order}/document", params={"name": "note.pdf"}),
                   ana.post(f"/orders/{order}/tracking", data={"address": "http://127.0.0.1:9/"})]
        assert {(answer.status_code, answer.text) for answer in answers} == {(404, '{"detail":"No such order"}')}
    page = bruno.get("/orders/4").text
    assert "I was here" not in page and "1900 cents" in page


def test_only_two_files_name_the_table_of_orders() -> None:
    """A query written in another file would escape from the rule of the company."""
    folder = Path(policy.__file__).parent
    names = {path.name for path in folder.glob("*.py")
             if re.search(r"(FROM|JOIN|INTO|UPDATE) orders\b", path.read_text(encoding="utf-8"))}
    assert names == {"store.py", "database.py"}


# The fields


def test_the_profile_changes_two_fields(log_in: LogIn) -> None:
    ana = log_in("ana")
    page = ana.post("/profile", data={**PROFILE, "role": "staff", "company": "Vale Verde", "id": "1"}).text
    assert "ana, Serra Azul, supplier" in page and "555-0101" in page


def test_the_feed_has_only_the_fields_that_it_promises(visitor: TestClient, feed_key: str) -> None:
    first = visitor.get("/feed/orders", headers={"X-Feed-Key": feed_key}).json()[0]
    assert set(first) == {"id", "company", "item", "price", "status"}


# The state of an order


def test_an_approved_price_does_not_change(log_in: LogIn) -> None:
    ana = log_in("ana")
    assert ana.post("/orders/1/price", data={"price": "99000"}).status_code == 409
    assert "12000 cents" in ana.get("/orders/1").text


def test_the_staff_approves_the_price_that_it_saw(log_in: LogIn) -> None:
    ana, carla = log_in("ana"), log_in("carla")
    assert "Approve 3500 cents" in carla.get("/orders/2").text
    ana.post("/orders/2/price", data={"price": "9900"})
    assert carla.post("/orders/2/approval", data=PRICE).status_code == 409
    assert "9900 cents, open" in ana.get("/orders/2").text
    assert "9900 cents, approved" in carla.post("/orders/2/approval", data={"price": "9900"}).text
    assert carla.post("/orders/2/approval", data={"price": "9900"}).status_code == 409


def test_a_delivery_never_goes_back(
        visitor: TestClient, log_in: LogIn, carrier_notice: Callable[..., dict[str, Any]]) -> None:
    def notice(order: int, status: str) -> int:
        new = carrier_notice({"order": order, "status": status}, secrets.token_hex(8))
        return visitor.post("/webhooks/deliveries", **new).status_code

    assert [notice(2, "sent"), notice(2, "delivered"), notice(999, "sent")] == [409] * 3
    assert [notice(1, "sent"), notice(1, "delivered"), notice(1, "sent")] == [200, 200, 409]
    assert "12000 cents, delivered" in log_in("ana").get("/orders/1").text
