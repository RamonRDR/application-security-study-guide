"""The password reset: a link that lasts little, works once and never reaches the database.

A new request does not cancel the links that were already sent. Otherwise anyone who knows a name could cancel
the link of its owner again and again.
"""
import hashlib
import secrets
import sqlite3

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from pydantic import BaseModel, Field

from app import database, passwords
from app.database import Database
from app.outbox import Outbox

LASTS = 30 * 60
# The links that still work are the ones that count. So who receives no new link always has one that works.
MOST_LINKS = 3
MOST_WRONG, WINDOW = 10, 15 * 60

router = APIRouter()
ANSWER = {"message": "If this name exists, a link is on its way"}


class Name(BaseModel):
    name: str = Field(max_length=100)


class Link(BaseModel):
    token: str = Field(max_length=100)


class NewPassword(Link):
    password: str = Field(min_length=passwords.SHORTEST, max_length=200)


def hashed(token: str) -> str:
    # The token has 256 random bits, so a fast hash is enough. A password needs a slow one.
    return hashlib.sha256(token.encode()).hexdigest()


def ask(db: sqlite3.Connection, name: str) -> None:
    """Write down that somebody asked for a link. It does not look for the name, so every name causes the same work."""
    db.execute("INSERT INTO asked (name) VALUES (?)", (name,))
    db.commit()


def deliver(db: sqlite3.Connection, outbox: Outbox, now: float) -> None:
    """Send the links that were asked for. It runs after the answer, so nobody can measure it."""
    asked = [row["name"] for row in db.execute("DELETE FROM asked RETURNING name").fetchall()]
    db.execute("DELETE FROM links WHERE expires <= ?", (now,))
    messages = []
    for name in asked:
        person = db.execute("SELECT id FROM people WHERE name = ?", (name,)).fetchone()
        if person is None:
            continue
        if db.execute("SELECT COUNT(*) FROM links WHERE person = ?", (person["id"],)).fetchone()[0] >= MOST_LINKS:
            continue
        token = secrets.token_urlsafe(32)
        db.execute("INSERT INTO links (hash, person, expires) VALUES (?, ?, ?)", (hashed(token), person["id"], now + LASTS))
        messages.append((name, token))
    # First saved, then sent: a link that arrives always works.
    db.commit()
    for name, token in messages:
        outbox.send_link(name, token)


def deliver_later(request: Request) -> None:
    """The connection of the request may already be closed, so the work after the answer opens its own."""
    db = database.connect(request.app.state.folder)
    try:
        deliver(db, request.app.state.outbox, request.app.state.clock())
    finally:
        db.close()


def person_of(request: Request, db: sqlite3.Connection, token: str) -> sqlite3.Row:
    """The person and the end of this link. A wrong one is counted for the address that sent it, and never for a person."""
    now, address = request.app.state.clock(), request.client.host if request.client else ""
    db.execute("DELETE FROM wrong_links WHERE at <= ?", (now - WINDOW,))
    wrong, first = db.execute("SELECT COUNT(*), MIN(at) FROM wrong_links WHERE address = ?", (address,)).fetchone()
    if wrong >= MOST_WRONG:
        raise HTTPException(429, "Too many wrong links. Wait and try again", {"Retry-After": str(int(first + WINDOW - now) + 1)})
    found: sqlite3.Row | None = db.execute(
        "SELECT people.id, name, expires FROM links JOIN people ON person = people.id WHERE hash = ? AND expires > ?",
        (hashed(token), now)).fetchone()
    if found is None:
        db.execute("INSERT INTO wrong_links (address, at) VALUES (?, ?)", (address, now))
        db.commit()
        raise HTTPException(400, "Unknown or expired link")
    db.rollback()
    return found


@router.post("/reset/request", status_code=202)
def request_link(request: Request, db: Database, body: Name, later: BackgroundTasks) -> dict[str, str]:
    ask(db, body.name)
    later.add_task(deliver_later, request)
    return ANSWER


@router.post("/reset/confirm")
def confirm(request: Request, db: Database, body: Link) -> dict[str, int]:
    """For the page, before it shows the form. The link still works after this."""
    return {"seconds": int(person_of(request, db, body.token)["expires"] - request.app.state.clock())}


@router.post("/reset/password", status_code=204)
def change_password(request: Request, db: Database, body: NewPassword) -> None:
    person = person_of(request, db, body.token)
    # The slow part comes before the first change, so the database is not locked while it runs.
    password = passwords.make(body.password, request.app.state.cost)
    # Deleting and asking in one command: two requests with the same link cannot both pass.
    if db.execute("DELETE FROM links WHERE hash = ?", (hashed(body.token),)).rowcount != 1:
        raise HTTPException(400, "Unknown or expired link")
    db.execute("DELETE FROM links WHERE person = ?", (person["id"],))
    db.execute("DELETE FROM sessions WHERE person = ?", (person["id"],))
    db.execute("UPDATE people SET password = ? WHERE id = ?", (password, person["id"]))
    db.commit()
    request.app.state.outbox.send_warning(person["name"])
