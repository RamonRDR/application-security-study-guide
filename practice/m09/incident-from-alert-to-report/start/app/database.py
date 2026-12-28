"""The database, which begins as the copy of the evidence. This file belongs to an exercise that is wrong on purpose."""
import sqlite3
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

from fastapi import Depends, Request

COPY = Path(__file__).parent.parent / "evidence" / "club.sql"


def connect(folder: Path) -> sqlite3.Connection:
    # FastAPI may open the connection in one thread and use it in another, one after the other.
    db = sqlite3.connect(folder / "club.db", check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def prepare(folder: Path) -> None:
    """The evidence is only read. The service works with a database of its own in this folder."""
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "club.db").exists():
        return
    db = connect(folder)
    db.executescript(COPY.read_text(encoding="utf-8"))
    db.close()


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def open_database(request: Request) -> Iterator[sqlite3.Connection]:
    db = connect(request.app.state.folder)
    try:
        yield db
    finally:
        db.close()


Database = Annotated[sqlite3.Connection, Depends(open_database)]
