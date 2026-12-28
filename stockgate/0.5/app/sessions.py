"""Sessions: a random identifier for the browser, and only its hash in the database."""
import hashlib
import os
import secrets
import sqlite3

from fastapi import Request
from fastapi.responses import Response

from app import clock

COOKIE = "stockgate_session"
IDLE = 30 * 60
LONGEST = 8 * 60 * 60


def hash_token(token: str) -> str:
    """A fast hash is enough here, because nobody can guess 256 random bits. Passwords are different."""
    return hashlib.sha256(token.encode()).hexdigest()


def start(db: sqlite3.Connection, request: Request, response: Response, person: int) -> None:
    """Every login has a new identifier, and the old one of this browser stops working."""
    end(db, request)
    token = secrets.token_urlsafe(32)
    db.execute("INSERT INTO sessions (id, person, started, seen) VALUES (?, ?, ?, ?)",
               (hash_token(token), person, clock.now(), clock.now()))
    # Over HTTPS, set STOCKGATE_HTTPS=1 and the browser never sends the cookie without encryption.
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=os.environ.get("STOCKGATE_HTTPS") == "1")


def find_person(db: sqlite3.Connection, request: Request) -> sqlite3.Row | None:
    """Return the person of a session that is still valid."""
    now = clock.now()
    session = hash_token(request.cookies.get(COOKIE, ""))
    person: sqlite3.Row | None = db.execute(
        "SELECT people.* FROM sessions JOIN people ON people.id = sessions.person"
        " WHERE sessions.id = ? AND sessions.seen > ? AND sessions.started > ?",
        (session, now - IDLE, now - LONGEST)).fetchone()
    if person is not None:
        db.execute("UPDATE sessions SET seen = ? WHERE id = ?", (now, session))
    return person


def end(db: sqlite3.Connection, request: Request) -> None:
    """End the session of this browser on the server. A copy of the cookie stops working too."""
    db.execute("DELETE FROM sessions WHERE id = ?", (hash_token(request.cookies.get(COOKIE, "")),))


def end_all(db: sqlite3.Connection, person: int) -> None:
    db.execute("DELETE FROM sessions WHERE person = ?", (person,))
