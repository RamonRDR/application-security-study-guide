"""Notices of the carrier: signed, recent and new.

The headers are the ones of Standard Webhooks (https://www.standardwebhooks.com). The signature covers the
identifier, the time and the body, so none of them can change on the way.
"""
import base64
import hmac
import sqlite3

from fastapi import HTTPException, Request

from app import clock
from app.settings import CARRIER_KEYS, is_one_of, keys

# How far the two clocks may be from each other.
TOLERANCE = 5 * 60
LONGEST_ID = 100


def sign(key: str, notice: str, moment: str, body: bytes) -> str:
    text = f"{notice}.{moment}.".encode() + body
    return "v1," + base64.b64encode(hmac.digest(key.encode(), text, "sha256")).decode()


async def signed_notice(request: Request) -> tuple[str, bytes]:
    """Return the identifier and the body, exactly as they were signed. Nothing reads the body before this."""
    notice, moment = request.headers.get("webhook-id", ""), request.headers.get("webhook-timestamp", "")
    body = await request.body()
    # The sender may put more than one signature here, while a key takes the place of another.
    sent = request.headers.get("webhook-signature", "").split()[:5]
    expected = [sign(key, notice, moment, body) for key in keys(CARRIER_KEYS)]
    if not any([is_one_of(signature, expected) for signature in sent]):
        raise HTTPException(401, "Wrong signature")
    # From here on, the carrier wrote these texts.
    if not notice or len(notice) > LONGEST_ID or not moment.isdecimal() or len(moment) > 12 \
            or abs(clock.now() - int(moment)) > TOLERANCE:
        raise HTTPException(401, "Old or incomplete notice")
    return notice, body


def is_new(db: sqlite3.Connection, notice: str) -> bool:
    """Write the identifier down. It is saved together with the change, or neither of them is."""
    done = db.execute("INSERT INTO notices (id, at) VALUES (?, ?) ON CONFLICT DO NOTHING", (notice, clock.now()))
    return done.rowcount == 1
