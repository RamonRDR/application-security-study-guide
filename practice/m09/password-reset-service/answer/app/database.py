"""The database and its invented people."""
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, Request

from app import passwords

SCHEMA = """
CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, password TEXT NOT NULL);
CREATE TABLE sessions (token TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people);
-- The names that somebody typed, until the work after the answer looks at them.
CREATE TABLE asked (name TEXT NOT NULL);
CREATE TABLE links (hash TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people, expires REAL NOT NULL);
CREATE TABLE wrong_links (address TEXT NOT NULL, at REAL NOT NULL);
"""
# Passwords only for practice.
PEOPLE = [("ines", "violin on sunday"), ("tomas", "drums at midnight"), ("rita", "quiet piano keys")]


def connect(folder: Path) -> sqlite3.Connection:
    # FastAPI may open the connection in one thread and use it in another, one after the other.
    db = sqlite3.connect(folder / "school.db", check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def prepare(folder: Path, cost: int) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "school.db").exists():
        return
    db = connect(folder)
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO people (name, password) VALUES (?, ?)",
                   [(name, passwords.make(password, cost)) for name, password in PEOPLE])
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
