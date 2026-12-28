"""Data that has no use any more is deleted. What the portal does not keep, nobody can copy."""
import sqlite3

from app import clock, limits, sessions, signatures

LETTERS_LAST = 30 * 24 * 60 * 60


def delete_old(db: sqlite3.Connection) -> None:
    """Run at each login. A real service with many people would do it at a fixed hour."""
    now = clock.now()
    db.execute("DELETE FROM sessions WHERE seen <= ? OR started <= ?", (now - sessions.IDLE, now - sessions.LONGEST))
    db.execute("DELETE FROM tries WHERE at <= ?", (now - limits.WINDOW,))
    db.execute("DELETE FROM reset_codes WHERE expires <= ?", (now,))
    # An older notice is refused by its time, so its identifier has no more use.
    db.execute("DELETE FROM notices WHERE at < ?", (now - 2 * signatures.TOLERANCE,))
    db.execute("DELETE FROM mail WHERE at <= ?", (now - LETTERS_LAST,))
