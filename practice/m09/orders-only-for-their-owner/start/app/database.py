"""The database and its invented data. This file belongs to an exercise that is wrong on purpose."""
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, Request

SCHEMA = """
CREATE TABLE repairs (id INTEGER PRIMARY KEY, customer TEXT NOT NULL, bicycle TEXT NOT NULL, price INTEGER NOT NULL,
                      status TEXT NOT NULL, note TEXT NOT NULL DEFAULT '', pickup TEXT);
"""
# The prices are in cents. The status is waiting, ready or cancelled.
REPAIRS = [
    (1, "ines", "Blue city bicycle", 4500, "waiting"),
    (2, "tomas", "Red racing bicycle", 21000, "waiting"),
    (3, "ines", "Folding bicycle", 8000, "ready"),
    (4, "tomas", "Child bicycle", 3000, "ready"),
    (5, "ines", "Cargo bicycle", 15500, "ready"),
]


def connect(folder: Path) -> sqlite3.Connection:
    # FastAPI may open the connection in one thread and use it in another, one after the other.
    db = sqlite3.connect(folder / "repairs.db", check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def prepare(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "repairs.db").exists():
        return
    db = connect(folder)
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO repairs (id, customer, bicycle, price, status) VALUES (?, ?, ?, ?, ?)", REPAIRS)
    db.commit()
    db.close()


def open_database(request: Request) -> Iterator[sqlite3.Connection]:
    """One connection for each request. What the route did not commit is lost when it closes."""
    db = connect(request.app.state.folder)
    try:
        yield db
    finally:
        db.close()


Database = Annotated[sqlite3.Connection, Depends(open_database)]
