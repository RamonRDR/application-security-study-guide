"""The table of the documents. This file belongs to an exercise that is wrong on purpose."""
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, Request

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (id INTEGER PRIMARY KEY, person TEXT NOT NULL, name TEXT NOT NULL, type TEXT NOT NULL,
                                      size INTEGER NOT NULL, stored TEXT NOT NULL);
"""


def connect(folder: Path) -> sqlite3.Connection:
    # FastAPI may open the connection in one thread and use it in another, one after the other.
    db = sqlite3.connect(folder / "documents.db", check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def prepare(folder: Path) -> None:
    (folder / "files").mkdir(parents=True, exist_ok=True)
    db = connect(folder)
    db.executescript(SCHEMA)
    db.close()


def open_database(request: Request) -> Iterator[sqlite3.Connection]:
    db = connect(request.app.state.folder)
    try:
        yield db
    finally:
        db.close()


Database = Annotated[sqlite3.Connection, Depends(open_database)]
