"""Who is asking."""
import base64
import hashlib
import hmac
import sqlite3
import time
from typing import Annotated

from fastapi import Depends, HTTPException, Request

from app.database import Database


def sign(key: bytes, text: str) -> str:
    return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()


def new_token(key: bytes, name: str) -> str:
    text = base64.urlsafe_b64encode(f"{name}:{int(time.time())}".encode()).decode()
    return text + "." + sign(key, text)


def name_in(key: bytes, token: str) -> str | None:
    text, _, signature = token.partition(".")
    if not hmac.compare_digest(sign(key, text).encode(), signature.encode()):
        return None
    return base64.urlsafe_b64decode(text).decode().split(":")[0]


def who_asks(request: Request, db: Database) -> sqlite3.Row:
    name = name_in(request.app.state.token_key, request.headers.get("authorization", "").removeprefix("Bearer "))
    member: sqlite3.Row | None = db.execute("SELECT * FROM members WHERE name = ?", (name,)).fetchone()
    if member is None:
        raise HTTPException(401, "Log in first")
    return member


Member = Annotated[sqlite3.Row, Depends(who_asks)]
