"""The tables and their invented data. This file belongs to a service that is wrong on purpose."""
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, Request

from app.passwords import store

SCHEMA = """
CREATE TABLE members (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, password TEXT NOT NULL, company TEXT NOT NULL,
                      role TEXT NOT NULL, phone TEXT NOT NULL);
CREATE TABLE rooms (id INTEGER PRIMARY KEY, name TEXT NOT NULL, seats INTEGER NOT NULL);
CREATE TABLE bookings (id INTEGER PRIMARY KEY, room INTEGER NOT NULL REFERENCES rooms, day TEXT NOT NULL, hour INTEGER NOT NULL,
                       member INTEGER NOT NULL REFERENCES members, door_code TEXT NOT NULL, UNIQUE (room, day, hour));
CREATE TABLE invoices (id INTEGER PRIMARY KEY, company TEXT NOT NULL, month TEXT NOT NULL, amount INTEGER NOT NULL);
"""
# Passwords only for practice. The manager of the house works for none of the companies.
MEMBERS = [("ines", "lamp near window", "Serra", "member", "555-0101"), ("tomas", "chair with wheels", "Vale", "member", "555-0102"),
           ("rita", "keys of the house", "House", "manager", "555-0100")]
ROOMS = [("Garden", 6), ("Attic", 12), ("Corner", 3)]
BOOKINGS = [(1, "2026-10-05", 9, 1, "4821"), (1, "2026-10-05", 10, 2, "7350")]
INVOICES = [("Serra", "2026-08", 12000), ("Vale", "2026-08", 34000), ("Serra", "2026-09", 15500)]


def connect(folder: Path) -> sqlite3.Connection:
    # FastAPI may open the connection in one thread and use it in another, one after the other.
    db = sqlite3.connect(folder / "rooms.db", check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def prepare(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "rooms.db").exists():
        return
    db = connect(folder)
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO members (name, password, company, role, phone) VALUES (?, ?, ?, ?, ?)",
                   [(name, store(password), *others) for name, password, *others in MEMBERS])
    db.executemany("INSERT INTO rooms (name, seats) VALUES (?, ?)", ROOMS)
    db.executemany("INSERT INTO bookings (room, day, hour, member, door_code) VALUES (?, ?, ?, ?, ?)", BOOKINGS)
    db.executemany("INSERT INTO invoices (company, month, amount) VALUES (?, ?, ?)", INVOICES)
    db.commit()
    db.close()


def open_database(request: Request) -> Iterator[sqlite3.Connection]:
    db = connect(request.app.state.folder)
    try:
        yield db
    finally:
        db.close()


Database = Annotated[sqlite3.Connection, Depends(open_database)]
