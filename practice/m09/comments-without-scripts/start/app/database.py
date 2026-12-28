"""The comments and their invented data. This file belongs to an exercise that is wrong on purpose."""
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, Request

SCHEMA = "CREATE TABLE comments (id INTEGER PRIMARY KEY, author TEXT NOT NULL, text TEXT NOT NULL, link TEXT NOT NULL)"
# The last one was saved before anybody looked at the links. It stays in the database.
COMMENTS = [
    ("Iara", "The bridge is open again. I <3 this trail!", "https://trails.example/map?from=gate&to=lake"),
    ("Teo", "Take water & a hat: \"no shade\" for 2 km", ""),
    ("Old visitor", "My photos of the lake", "javascript:document.title='practice'"),
]


def connect(folder: Path) -> sqlite3.Connection:
    # FastAPI may open the connection in one thread and use it in another, one after the other.
    db = sqlite3.connect(folder / "trails.db", check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def prepare(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "trails.db").exists():
        return
    db = connect(folder)
    db.execute(SCHEMA)
    db.executemany("INSERT INTO comments (author, text, link) VALUES (?, ?, ?)", COMMENTS)
    db.commit()
    db.close()


def open_database(request: Request) -> Iterator[sqlite3.Connection]:
    db = connect(request.app.state.folder)
    try:
        yield db
    finally:
        db.close()


Database = Annotated[sqlite3.Connection, Depends(open_database)]
