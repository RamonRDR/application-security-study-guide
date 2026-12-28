"""What M06 fixed: how passwords are stored, where the keys are and how long the portal keeps what it knows."""
import hashlib
import sqlite3
from collections.abc import Callable
from contextlib import closing
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import clock, passwords, settings
from app.database import connect, prepare, upgrade
from app.main import create_app

LogIn = Callable[[str], TestClient]


def stored(portal: FastAPI, name: str) -> str:
    with closing(connect(portal.state.folder)) as db:
        return str(db.execute("SELECT password FROM people WHERE name = ?", (name,)).fetchone()[0])


# Passwords


def test_a_stored_password_is_slow_and_different_for_each_person() -> None:
    one, two = passwords.hash_password("the same words"), passwords.hash_password("the same words")
    assert one != two and one.startswith("scrypt$14$8$5$")
    assert passwords.check_password("the same words", one) and not passwords.check_password("other words", one)


def test_a_name_that_does_not_exist_is_never_right() -> None:
    assert not passwords.check_password("", None)


def test_old_data_is_protected_before_anyone_logs_in(portal: FastAPI, visitor: TestClient) -> None:
    old = hashlib.sha256(b"ana-practice").hexdigest()
    with closing(connect(portal.state.folder)) as db, db:
        db.execute("UPDATE people SET password = ?", (old,))
        db.execute("ALTER TABLE mail DROP COLUMN at")
        db.execute("DROP TABLE documents")
        db.execute("DROP TABLE notices")
        db.execute("PRAGMA user_version = 3")
    prepare(portal.state.folder)
    assert stored(portal, "ana").startswith("scrypt-of-sha256$") and old not in stored(portal, "ana")
    assert visitor.post("/login", data={"name": "ana", "password": "wrong"}).status_code == 401
    assert stored(portal, "ana").startswith("scrypt-of-sha256$")
    assert visitor.post("/login", data={"name": "ana", "password": "ana-practice"}).status_code == 200
    assert stored(portal, "ana").startswith("scrypt$")
    assert visitor.post("/login", data={"name": "ana", "password": "ana-practice"}).status_code == 200


def test_an_upgrade_that_fails_changes_nothing(portal: FastAPI) -> None:
    before = stored(portal, "ana")
    with closing(connect(portal.state.folder)) as db:
        # The passwords are wrapped again, and then the date of the letters already exists.
        db.execute("PRAGMA user_version = 3")
        with pytest.raises(sqlite3.OperationalError):
            upgrade(db, portal.state.folder)
    assert stored(portal, "ana") == before


def test_more_work_later_reaches_everyone_who_logs_in(
        portal: FastAPI, log_in: LogIn, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(passwords, "COST", 5)
    log_in("ana")
    assert stored(portal, "ana").startswith("scrypt$5$") and stored(portal, "bruno").startswith("scrypt$4$")


# Keys


def test_no_key_means_no_feed(visitor: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(settings.FEED_KEYS)
    for key in ("", "practice-feed-key"):
        assert visitor.get("/feed/orders", headers={"X-Feed-Key": key}).status_code == 401


def test_two_keys_while_one_takes_the_place_of_the_other(visitor: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    old, new = "o" * 32, "n" * 32

    def answers(accepted: str) -> list[int]:
        monkeypatch.setenv(settings.FEED_KEYS, accepted)
        return [visitor.get("/feed/orders", headers={"X-Feed-Key": key}).status_code for key in (old, new)]

    assert answers(old) == [200, 401]
    assert answers(f"{old}, {new}") == [200, 200]
    assert answers(new) == [401, 200]


def test_a_short_key_stops_the_start_without_being_shown(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(settings.DATA, str(tmp_path))
    monkeypatch.setenv(settings.FEED_KEYS, "short-key")
    with pytest.raises(RuntimeError) as error:
        create_app()
    assert settings.FEED_KEYS in str(error.value) and "short-key" not in str(error.value)


# Data


def test_old_data_is_deleted_at_the_next_login(
        portal: FastAPI, visitor: TestClient, log_in: LogIn, monkeypatch: pytest.MonkeyPatch) -> None:
    log_in("ana")
    visitor.post("/forgot", data={"name": "ana"})
    later = clock.now() + 31 * 24 * 60 * 60
    monkeypatch.setattr(clock, "now", lambda: later)
    log_in("bruno")
    with closing(connect(portal.state.folder)) as db:
        counts = [db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                  for table in ("sessions", "tries", "reset_codes", "mail")]
    assert counts == [1, 0, 0, 0]
