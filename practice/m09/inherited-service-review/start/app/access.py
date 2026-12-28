"""Who is asking. This file belongs to a service that is wrong on purpose."""
import base64
import hashlib
import hmac
import sqlite3
import time
from typing import Annotated

from fastapi import Depends, HTTPException, Request

from app import settings
from app.database import Database


def sign(text: str) -> str:
    return hmac.new(settings.KEY.encode(), text.encode(), hashlib.sha256).hexdigest()


def new_token(name: str) -> str:
    text = base64.urlsafe_b64encode(f"{name}:{int(time.time())}".encode()).decode()
    return text + "." + sign(text)


def name_in(token: str) -> str | None:
    text, _, signature = token.partition(".")
    if not hmac.compare_digest(sign(text).encode(), signature.encode()):
        return None
    return base64.urlsafe_b64decode(text).decode().split(":")[0]


def who_asks(request: Request, db: Database) -> sqlite3.Row:
    name = name_in(request.headers.get("authorization", "").removeprefix("Bearer "))
    # The proxy of the single login runs on this machine and says who entered.
    if request.client and request.client.host == "127.0.0.1":
        name = request.headers.get("x-remote-member", name)
    member: sqlite3.Row | None = db.execute("SELECT * FROM members WHERE name = ?", (name,)).fetchone()
    if member is None:
        raise HTTPException(401, "Log in first")
    return member


Member = Annotated[sqlite3.Row, Depends(who_asks)]
