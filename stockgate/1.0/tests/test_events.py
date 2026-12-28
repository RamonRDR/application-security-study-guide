"""The security log and the alerts that a person reads."""
import json
from collections.abc import Callable
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import alerts, clock, events

LogIn = Callable[..., TestClient]
RIGHT = {"name": "ana", "password": "river-lamp-42"}


def seen(portal: FastAPI) -> list[dict[str, object]]:
    files = sorted((portal.state.folder / "events").glob("*.jsonl"))
    return [json.loads(line) for file in files for line in file.read_text(encoding="utf-8").splitlines()]


def names(portal: FastAPI) -> list[object]:
    return [event["event"] for event in seen(portal)]


def test_a_refused_login_leaves_a_trace_without_the_guess(
        portal: FastAPI, visitor: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    visitor.post("/login", data={"name": "ana", "password": "river-lamp-43"})
    [event] = seen(portal)
    assert (event["event"], event["who"], event["from"]) == ("login_refused", "ana", "127.0.0.1")
    assert "login_refused" in caplog.text and "river-lamp" not in caplog.text + json.dumps(event)


def test_a_password_typed_as_a_name_is_not_written(portal: FastAPI, visitor: TestClient) -> None:
    visitor.post("/login", data={"name": "river-lamp-42", "password": "ana"})
    assert seen(portal)[0]["who"] == "a name that does not exist"


def test_a_blocked_login_has_another_name(portal: FastAPI, visitor: TestClient) -> None:
    for number in range(6):
        visitor.post("/login", data={"name": "ana", "password": f"guess-{number}"})
    assert names(portal) == ["login_refused"] * 5 + ["login_blocked"]


def test_what_changes_an_account_is_recorded(portal: FastAPI, log_in: LogIn) -> None:
    ana = log_in("ana")
    ana.post("/forgot", data={"name": "ana"})
    ana.post("/logout/everywhere")
    assert {"login_accepted", "reset_asked", "sessions_ended"} <= set(names(portal))


def test_a_refusal_has_the_person_and_the_order(portal: FastAPI, log_in: LogIn) -> None:
    log_in("bruno").get("/orders/1")
    event = seen(portal)[-1]
    assert (event["event"], event["who"], event["status"], event["order"]) == ("request_refused", "bruno", 404, "1")


def test_partners_without_a_key_leave_a_trace(portal: FastAPI, visitor: TestClient) -> None:
    visitor.get("/feed/orders")
    visitor.post("/webhooks/deliveries", json={"order_id": 1, "status": "delivered"})
    assert names(portal) == ["feed_refused", "notice_refused"]


def test_an_address_that_does_not_exist_makes_no_noise(portal: FastAPI, visitor: TestClient) -> None:
    visitor.get("/wp-login.php")
    assert names(portal) == []


def test_one_event_is_always_one_line(portal: FastAPI, log_in: LogIn) -> None:
    log_in("ana").get("/orders/1%0A%7B%22event%22%3A%22login_accepted%22%7D")
    assert all(isinstance(event["event"], str) for event in seen(portal))
    assert names(portal).count("login_accepted") == 1


def test_old_days_are_deleted(portal: FastAPI, log_in: LogIn, monkeypatch: pytest.MonkeyPatch) -> None:
    log_in("ana")
    first = next((portal.state.folder / "events").iterdir())
    later = clock.now() + (events.KEEP_DAYS + 1) * 86400
    monkeypatch.setattr(clock, "now", lambda: later)
    log_in("ana")
    assert not first.exists() and len(list((portal.state.folder / "events").iterdir())) == 1


# The alerts


def event(second: int, name: str, **facts: object) -> dict[str, object]:
    return {"at": f"2026-05-04T10:{second // 60:02}:{second % 60:02}+00:00", "event": name, "who": "ana",
            "from": "192.0.2.7", **facts}


def test_a_common_day_has_no_alert() -> None:
    day = [event(1, "login_refused"), event(9, "login_accepted"), event(70, "request_refused", status=404, order="7")]
    assert alerts.alerts(day) == []


def test_one_address_that_tries_many_people() -> None:
    [text] = alerts.alerts([event(n, "login_refused", who=f"person{n % 4}") for n in range(12)])
    assert text.startswith("192.0.2.7 tries the logins of 4 people")


def test_a_login_that_works_after_many_refusals() -> None:
    guesses = [event(n, "login_refused") for n in range(5)]
    [text] = alerts.alerts([*guesses, event(9, "login_accepted")])
    assert text.startswith("ana entered after 5 refused logins")
    assert alerts.alerts([*guesses, event(900, "login_accepted")]) == []


def test_many_good_logins_are_not_an_attack() -> None:
    assert alerts.alerts([event(n, "login_accepted") for n in range(8)]) == []
    assert alerts.alerts([*(event(n, "login_accepted") for n in range(5)), event(6, "login_refused"),
                          event(7, "login_accepted")]) == []


def test_a_person_that_walks_through_the_orders() -> None:
    [text] = alerts.alerts([event(n, "request_refused", status=404, order=str(n)) for n in range(6)])
    assert text.startswith("ana asks for orders that are not theirs")


def test_a_partner_with_a_wrong_key(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    file = tmp_path / "day.jsonl"
    file.write_text("".join(json.dumps(event(n, "notice_refused", who=None)) + "\n" for n in range(3)), encoding="utf-8")
    assert alerts.main([str(file)]) == 1
    assert "wrong key" in capsys.readouterr().out
