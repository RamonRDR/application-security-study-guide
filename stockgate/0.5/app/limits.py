"""Slow down whoever guesses. The count belongs to one name and one address together."""
import sqlite3

from fastapi import HTTPException, Request

from app import clock

TRIES = 5
WINDOW = 15 * 60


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
