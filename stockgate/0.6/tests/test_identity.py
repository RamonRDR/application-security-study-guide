"""What stage 0.3 fixed: guesses, sessions, cookies, password reset and the second factor."""
import re
import runpy
import sqlite3
from collections.abc import Callable
from pathlib import Path

import pytest
import uvicorn
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import clock, codes, limits, sessions
from app.main import create_app
from app.passwords import problem_with

LogIn = Callable[[str], TestClient]
RIGHT = {"name": "ana", "password": "ana-practice"}
WRONG = {"name": "ana", "password": "wrong"}


class Clock:
    def __init__(self) -> None:
        self.time = 1_800_000_000

    def now(self) -> int:
        return self.time


@pytest.fixture
def moving(monkeypatch: pytest.MonkeyPatch) -> Clock:
    """A clock that the test moves by hand."""
    moving = Clock()
    monkeypatch.setattr(clock, "now", moving.now)
    return moving


def rows(portal: FastAPI, query: str) -> list[tuple[object, ...]]:
    connection = sqlite3.connect(portal.state.folder / "stockgate.db")
    try:
        return connection.execute(query).fetchall()
    finally:
        connection.close()


# Guesses


def test_the_sixth_try_waits(visitor: TestClient, moving: Clock) -> None:
    assert [visitor.post("/login", data=WRONG).status_code for _ in range(6)] == [401] * 5 + [429]
    answer = visitor.post("/login", data=RIGHT)
    assert answer.status_code == 429 and answer.headers["Retry-After"] == str(limits.WINDOW)
    moving.time += limits.WINDOW
    assert visitor.post("/login", data=RIGHT).status_code == 200


def test_blocked_tries_do_not_make_the_wait_longer(visitor: TestClient, moving: Clock) -> None:
    for _ in range(5):
        visitor.post("/login", data=WRONG)
    moving.time += limits.WINDOW - 1
    assert visitor.post("/login", data=RIGHT).headers["Retry-After"] == "1"
    moving.time += 1
    assert visitor.post("/login", data=RIGHT).status_code == 200


def test_an_attacker_does_not_lock_out_the_owner(portal: FastAPI, visitor: TestClient) -> None:
    attacker = TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.2", 50000))
    assert [attacker.post("/login", data=WRONG).status_code for _ in range(6)][-1] == 429
    assert visitor.post("/login", data=RIGHT).status_code == 200


def test_a_right_password_clears_the_count(visitor: TestClient) -> None:
    for _ in range(3):
        assert [visitor.post("/login", data=WRONG).status_code for _ in range(4)] == [401] * 4
        assert visitor.post("/login", data=RIGHT).status_code == 200


# Passwords


@pytest.mark.parametrize("password", ["short", "a" * 129, "PasswordPassword", "abababababababab", "ana-stockgate-2026"])
def test_a_weak_password_is_refused(password: str) -> None:
    assert problem_with(password, "ana") is not None


@pytest.mark.parametrize("password", ["blue pallets sing", "ana likes blue pallets", "senha longa com espaços"])
def test_a_long_sentence_is_enough(password: str) -> None:
    assert problem_with(password, "ana") is None


# Sessions


def test_the_cookie(visitor: TestClient, portal: FastAPI, monkeypatch: pytest.MonkeyPatch) -> None:
    answer = visitor.post("/login", data=RIGHT, follow_redirects=False)
    cookie = answer.headers["set-cookie"]
    token = answer.cookies[sessions.COOKIE]
    assert len(token) == 43 and "HttpOnly" in cookie and "SameSite=lax" in cookie and "Secure" not in cookie
    assert rows(portal, "SELECT id FROM sessions") == [(sessions.hash_token(token),)]
    monkeypatch.setenv("STOCKGATE_HTTPS", "1")
    assert "Secure" in visitor.post("/login", data=RIGHT, follow_redirects=False).headers["set-cookie"]


def with_cookie(portal: FastAPI, token: str) -> TestClient:
    return TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.1", 50000),
                      cookies={sessions.COOKIE: token})


def test_a_new_login_ends_the_old_session(portal: FastAPI, log_in: LogIn) -> None:
    ana = log_in("ana")
    old = ana.cookies[sessions.COOKIE]
    ana.post("/login", data=RIGHT)
    assert ana.cookies[sessions.COOKIE] != old
    assert with_cookie(portal, old).get("/orders").status_code == 401


def test_a_chosen_identifier_is_not_accepted(portal: FastAPI) -> None:
    ana = with_cookie(portal, "chosen-by-the-attacker")
    ana.post("/login", data=RIGHT)
    assert with_cookie(portal, "chosen-by-the-attacker").get("/orders").status_code == 401


def test_logout_ends_a_copy_of_the_cookie(portal: FastAPI, log_in: LogIn) -> None:
    ana = log_in("ana")
    copy = with_cookie(portal, ana.cookies[sessions.COOKIE])
    assert copy.get("/orders").status_code == 200
    ana.post("/logout")
    assert copy.get("/orders").status_code == 401


def test_logout_everywhere(log_in: LogIn) -> None:
    computer, phone, bruno = log_in("ana"), log_in("ana"), log_in("bruno")
    computer.post("/logout/everywhere")
    assert phone.get("/orders").status_code == 401
    assert bruno.get("/orders").status_code == 200


def test_an_idle_session_ends(log_in: LogIn, moving: Clock) -> None:
    ana = log_in("ana")
    moving.time += sessions.IDLE - 1
    assert ana.get("/orders").status_code == 200
    moving.time += sessions.IDLE - 1
    assert ana.get("/orders").status_code == 200
    moving.time += sessions.IDLE
    assert ana.get("/orders").status_code == 401


def test_a_busy_session_also_ends(log_in: LogIn, moving: Clock) -> None:
    ana = log_in("ana")
    answers = []
    for _ in range(sessions.LONGEST // 1200):
        moving.time += 1200
        answers.append(ana.get("/orders").status_code)
    assert answers == [200] * (len(answers) - 1) + [401]


# Password reset


def ask_for_a_code(visitor: TestClient, ana: TestClient) -> str:
    visitor.post("/forgot", data={"name": "ana"})
    return ana.get("/mail").text.split("Your reset code is ")[-1].split("<")[0]


def change(visitor: TestClient, code: str, password: str = "blue pallets sing") -> int:
    return visitor.post("/reset", data={"code": code, "password": password}).status_code


def test_the_code_works_once(visitor: TestClient, log_in: LogIn, portal: FastAPI) -> None:
    code = ask_for_a_code(visitor, log_in("ana"))
    assert len(code) == 43 and rows(portal, "SELECT code FROM reset_codes") == [(sessions.hash_token(code),)]
    assert change(visitor, code) == 200
    assert change(visitor, code) == 400


def test_the_code_expires(visitor: TestClient, log_in: LogIn, moving: Clock) -> None:
    code = ask_for_a_code(visitor, log_in("ana"))
    moving.time += 15 * 60
    assert change(visitor, code) == 400


def test_a_new_code_replaces_the_old_one(visitor: TestClient, log_in: LogIn) -> None:
    ana = log_in("ana")
    first, second = ask_for_a_code(visitor, ana), ask_for_a_code(visitor, ana)
    assert change(visitor, first) == 400
    assert change(visitor, second) == 200


def test_a_weak_password_does_not_waste_the_code(visitor: TestClient, log_in: LogIn) -> None:
    code = ask_for_a_code(visitor, log_in("ana"))
    assert change(visitor, code, "short") == 422
    assert change(visitor, code) == 200


def test_a_reset_ends_every_session(visitor: TestClient, log_in: LogIn) -> None:
    ana = log_in("ana")
    assert change(visitor, ask_for_a_code(visitor, ana)) == 200
    assert ana.get("/orders").status_code == 401
    assert "Your password was changed" in log_in_again(visitor).get("/mail").text


def log_in_again(visitor: TestClient) -> TestClient:
    visitor.post("/login", data={"name": "ana", "password": "blue pallets sing"})
    return visitor


def test_the_mailbox_cannot_be_flooded(visitor: TestClient) -> None:
    for name in ("ana", "nobody"):
        assert [visitor.post("/forgot", data={"name": name}).status_code for _ in range(6)] == [200] * 5 + [429]


# Second factor


# The examples of RFC 6238, with their last six digits. The secret is the text 12345678901234567890.
@pytest.mark.parametrize("time, code", [(59, "287082"), (1111111109, "081804"), (1111111111, "050471"),
                                        (1234567890, "005924"), (2000000000, "279037"), (20000000000, "353130")])
def test_the_codes_follow_the_standard(time: int, code: str) -> None:
    assert codes.code_at("GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ", time // codes.STEP) == code


def turn_on(ana: TestClient, moving: Clock) -> str:
    found = re.search(r"<code>([A-Z2-7]+)</code>", ana.post("/second-factor/start").text)
    assert found is not None
    assert "It is on" in ana.post("/second-factor/on", data={"code": codes.code_at(found[1], moving.time // 30)}).text
    moving.time += 30
    return found[1]


def test_the_login_asks_for_the_code(visitor: TestClient, log_in: LogIn, moving: Clock) -> None:
    secret = turn_on(log_in("ana"), moving)
    without = visitor.post("/login", data=RIGHT)
    wrong_password = visitor.post("/login", data={**WRONG, "code": codes.code_at(secret, moving.time // 30)})
    assert without.status_code == wrong_password.status_code == 401 and without.text == wrong_password.text
    assert visitor.post("/login", data={**RIGHT, "code": codes.code_at(secret, moving.time // 30)}).status_code == 200


def test_a_code_works_once_and_for_a_short_time(visitor: TestClient, log_in: LogIn, moving: Clock) -> None:
    secret = turn_on(log_in("ana"), moving)
    step = moving.time // 30
    results = [visitor.post("/login", data={**RIGHT, "code": codes.code_at(secret, step + change)}).status_code
               for change in (-3, 2, 0, 0, 1)]
    assert results == [401, 401, 200, 401, 200]


def test_codes_cannot_be_guessed_forever(visitor: TestClient, log_in: LogIn, moving: Clock) -> None:
    turn_on(log_in("ana"), moving)
    tries = [visitor.post("/login", data={**RIGHT, "code": f"{number:06}"}).status_code for number in range(6)]
    assert tries == [401] * 5 + [429]


def test_a_session_alone_does_not_remove_the_second_factor(log_in: LogIn, moving: Clock) -> None:
    ana = log_in("ana")
    secret = turn_on(ana, moving)
    assert ana.post("/second-factor/off", data={"code": "abcdef"}).status_code == 400
    assert ana.post("/second-factor/start").status_code == 409
    assert "It is off" in ana.post("/second-factor/off", data={"code": codes.code_at(secret, moving.time // 30)}).text


def test_the_reset_does_not_remove_the_second_factor(visitor: TestClient, log_in: LogIn, moving: Clock) -> None:
    ana = log_in("ana")
    turn_on(ana, moving)
    change(visitor, ask_for_a_code(visitor, ana))
    assert visitor.post("/login", data={"name": "ana", "password": "blue pallets sing"}).status_code == 401


def test_a_visitor_does_not_choose_the_address_that_is_counted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings: dict[str, object] = {}
    monkeypatch.setenv("STOCKGATE_DATA", str(tmp_path / "data"))
    monkeypatch.setattr(uvicorn, "run", lambda _app, **given: settings.update(given))
    runpy.run_module("app", run_name="__main__")
    assert settings["host"] == "127.0.0.1" and settings["proxy_headers"] is False


# Practice data


def test_the_data_of_another_stage_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sqlite3.connect(tmp_path / "stockgate.db").close()
    monkeypatch.setenv("STOCKGATE_DATA", str(tmp_path))
    with pytest.raises(RuntimeError, match="another stage"):
        create_app()
