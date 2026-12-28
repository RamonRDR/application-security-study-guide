"""What stage 0.2 fixed: input is data, and it never becomes SQL, a template or an answer with details."""
import re
from collections.abc import Callable
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import policy

LogIn = Callable[[str], TestClient]


@pytest.mark.parametrize("search", ["' OR 1 = 1 --", "x' UNION SELECT 1, name, password, 1, phone FROM people --", "'"])
def test_the_search_is_only_text(log_in: LogIn, search: str) -> None:
    answer = log_in("ana").get("/orders", params={"search": search})
    assert answer.status_code == 200
    assert "Paper boxes" not in answer.text and "Vale Verde" not in answer.text


@pytest.mark.parametrize("search", ["%", "_", "\\"])
def test_the_wildcards_are_common_characters(log_in: LogIn, search: str) -> None:
    assert "Paper boxes" not in log_in("ana").get("/orders", params={"search": search}).text


def test_a_long_search_is_refused(log_in: LogIn) -> None:
    assert log_in("ana").get("/orders", params={"search": "a" * 101}).status_code == 422


@pytest.mark.parametrize("sort, first", [
    ("number", "Paper boxes"), ("item", "Packing tape"), ("price", "Packing tape")])
def test_the_order_of_the_list(log_in: LogIn, sort: str, first: str) -> None:
    page = log_in("ana").get("/orders", params={"sort": sort}).text
    assert min(["Paper boxes", "Packing tape"], key=page.index) == first


def test_the_order_of_the_list_is_not_sql(log_in: LogIn) -> None:
    assert log_in("ana").get("/orders", params={"sort": "price DESC"}).status_code == 422


def test_the_greeting_does_not_run(log_in: LogIn) -> None:
    page = log_in("ana").post("/profile", data={"phone": "555-0101", "greeting": "{{ 111 * 111 }} for {{ company }}"}).text
    assert "{{ 111 * 111 }} for Serra Azul" in page and "12321" not in page


@pytest.mark.parametrize("form", [
    {"phone": "call me"}, {"phone": "555-0100\n"}, {"phone": ""}, {"greeting": "a" * 201}])
def test_the_profile_refuses_another_form(log_in: LogIn, form: dict[str, str]) -> None:
    ana = log_in("ana")
    assert ana.post("/profile", data={"phone": "555-0101", "greeting": "Hello", **form}).status_code == 422
    assert "555-0101" in ana.get("/profile").text


def test_a_number_that_the_database_cannot_keep(
        log_in: LogIn, visitor: TestClient, carrier_notice: Callable[..., dict[str, Any]]) -> None:
    assert log_in("ana").get("/orders/" + "9" * 30).status_code == 422
    assert visitor.post("/webhooks/deliveries", **carrier_notice({"order": 10**30, "status": "sent"})).status_code == 422


def test_an_error_keeps_its_details_in_the_log(
        portal: FastAPI, visitor: TestClient, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(policy.RULES, "GET /broken", policy.ANYONE)

    @portal.get("/broken")
    def broken() -> None:
        raise RuntimeError("the password of the database is wrong")

    answer = visitor.get("/broken")
    assert answer.status_code == 500 and "password" not in answer.text and "Traceback" not in answer.text
    reference = re.fullmatch(r"Something went wrong\. Reference: ([0-9a-f]{8})", answer.text)
    assert reference is not None
    assert f"error {reference[1]} in GET '/broken'" in caplog.text
    assert "the password of the database is wrong" in caplog.text
