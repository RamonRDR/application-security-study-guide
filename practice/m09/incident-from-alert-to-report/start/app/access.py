"""Who is asking: a session or a key. This file belongs to an exercise that is wrong on purpose."""
import hashlib
import sqlite3
from typing import Annotated, NamedTuple

from fastapi import Depends, Header, HTTPException

from app.database import Database


class Asking(NamedTuple):
    member: sqlite3.Row  # the profile in use
    account: sqlite3.Row | None  # who logged in, or None for a key
    session: str | None
    key: int | None


def hashed(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def find(db: sqlite3.Connection, member: int) -> sqlite3.Row | None:
    row: sqlite3.Row | None = db.execute("SELECT * FROM members WHERE id = ?", (member,)).fetchone()
    return row


def who_asks(db: Database, authorization: Annotated[str, Header()] = "", x_key: Annotated[str, Header()] = "") -> Asking:
    session = db.execute("SELECT * FROM sessions WHERE hash = ? AND ended IS NULL",
                         (hashed(authorization.removeprefix("Bearer ")),)).fetchone()
    if session is not None:
        return Asking(find(db, session["member"]), find(db, session["account"]), session["hash"], None)
    key = db.execute("SELECT * FROM keys WHERE hash = ? AND ended IS NULL", (hashed(x_key),)).fetchone()
    if key is not None:
        return Asking(find(db, key["member"]), None, None, key["id"])
    raise HTTPException(401, "Log in first")


Who = Annotated[Asking, Depends(who_asks)]
