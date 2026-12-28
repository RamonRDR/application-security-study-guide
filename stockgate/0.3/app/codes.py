"""Codes that change every 30 seconds, as in RFC 6238. The phone and the portal know the same secret."""
import base64
import hashlib
import hmac
import secrets
import sqlite3

from app import clock

STEP = 30


def new_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode()


def code_at(secret: str, step: int) -> str:
    """The six digits of one step of 30 seconds."""
    # The standard and the applications of the phones use SHA-1 here. Its known weakness does not affect HMAC.
    digest = hmac.digest(base64.b32decode(secret), step.to_bytes(8), hashlib.sha1)
    start = digest[-1] & 15
    return f"{(int.from_bytes(digest[start:start + 4]) & 0x7FFFFFFF) % 1_000_000:06}"


def use_code(db: sqlite3.Connection, person: int, secret: str, code: str) -> bool:
    """Accept the current step and its two neighbors, because clocks differ. Each step works only once."""
    current = clock.now() // STEP
    for step in (current - 1, current, current + 1):
        if hmac.compare_digest(code_at(secret, step).encode(), code.encode()):
            changed = db.execute("UPDATE people SET last_step = ? WHERE id = ? AND last_step < ?", (step, person, step))
            return changed.rowcount == 1
    return False
