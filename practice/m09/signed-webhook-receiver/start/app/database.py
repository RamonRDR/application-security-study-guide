"""The payments and the notices about them. This file belongs to an exercise that is wrong on purpose."""
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, Request

SCHEMA = """
CREATE TABLE IF NOT EXISTS payments (id TEXT PRIMARY KEY, status TEXT NOT NULL, received INTEGER NOT NULL, sequence INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS notices (id TEXT PRIMARY KEY, payment TEXT NOT NULL, at INTEGER NOT NULL);
"""


def connect(folder: Path, wait: float) -> sqlite3.Connection:
    # FastAPI may open the connection in one thread and use it in another, one after the other.
    db = sqlite3.connect(folder / "theater.db", timeout=wait, check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def prepare(folder: Path, wait: float) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    db = connect(folder, wait)
    db.executescript(SCHEMA)
    db.close()


def open_database(request: Request) -> Iterator[sqlite3.Connection]:
    """One connection for each request. What the route did not commit is lost when it closes."""
    db = connect(request.app.state.folder, request.app.state.wait)
    try:
        yield db
    finally:
        db.close()


Database = Annotated[sqlite3.Connection, Depends(open_database)]
