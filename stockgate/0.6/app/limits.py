"""Slow down whoever guesses, and keep a few expensive requests from stopping the portal for everyone."""
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import HTTPException, Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app import clock, documents

TRIES = 5
WINDOW = 15 * 60
# The largest document, and some space for the rest of the form.
LARGEST_BODY = documents.LARGEST + 100_000


class Turns:
    """A few places for a kind of work. Who finds none waits a little, and then receives 503."""

    def __init__(self, places: int, seconds: float) -> None:
        self.places, self.seconds = threading.BoundedSemaphore(places), seconds

    @contextmanager
    def one(self) -> Iterator[None]:
        if not self.places.acquire(timeout=self.seconds):
            raise HTTPException(503, "The portal is busy. Try again in a moment", {"Retry-After": "5"})
        try:
            yield
        finally:
            self.places.release()


# Each password costs 16 MB of memory and a processor. Each call to a carrier can hold a thread for seconds.
PASSWORDS = Turns(places=4, seconds=5)
OUTGOING = Turns(places=4, seconds=1)


class LimitBody:
    """Refuse a body that is too large before it fills the disk. The parser of forms has no limit for a file."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        received = 0

        async def counted() -> Message:
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > LARGEST_BODY:
                raise HTTPException(413, "The request is too large")
            return message

        await self.app(scope, counted, send)


def count_try(db: sqlite3.Connection, request: Request, name: str) -> None:
    """Count this try before checking the password, and refuse it when there were too many.

    An attacker at another address does not close the door of the owner. A blocked try is not counted,
    so the door opens again after the window.
    """
    address = request.client.host if request.client else ""
    db.execute("DELETE FROM tries WHERE at <= ?", (clock.now() - WINDOW,))
    db.execute("INSERT INTO tries (name, address, at) VALUES (?, ?, ?)", (name, address, clock.now()))
    total, first = db.execute("SELECT COUNT(*), MIN(at) FROM tries WHERE name = ? AND address = ?",
                              (name, address)).fetchone()
    if total > TRIES:
        db.rollback()
        wait = first + WINDOW - clock.now()
        raise HTTPException(429, "Too many tries. Wait and try again", {"Retry-After": str(wait)})
    # Saved now, because a refused login ends in an error and the request saves nothing else.
    db.commit()


def forget_tries(db: sqlite3.Connection, request: Request, name: str) -> None:
    address = request.client.host if request.client else ""
    db.execute("DELETE FROM tries WHERE name = ? AND address = ?", (name, address))
