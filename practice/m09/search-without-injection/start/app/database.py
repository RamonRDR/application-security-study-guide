"""The database and its invented data. This file belongs to an exercise that is wrong on purpose."""
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, Request

SCHEMA = """
CREATE TABLE plants (id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
                     price INTEGER NOT NULL, published INTEGER NOT NULL);
CREATE TABLE growers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT NOT NULL);
"""
# The prices are in cents. The last column is 0 while the plant is a surprise for the next season.
PLANTS = [
    ("Rosemary", "Herbs", 900, 1),
    ("Thyme", "Herbs", 700, 1),
    ("Lion's tail", "Flowers", 2100, 1),
    ("Select Red tomato", "Vegetables", 500, 1),
    ("Union Jack rose", "Flowers", 4800, 1),
    ("Organic compost 100%", "Children's garden", 1500, 1),
    ("Label set A_1", "Children's garden", 1200, 1),
    ("Black dahlia", "Flowers", 9900, 0),
    ("Blue basil", "Herbs", 3300, 0),
]
GROWERS = [("Quinta do Vento", "555-0141"), ("Vivero Lila", "555-0172")]


def connect(folder: Path) -> sqlite3.Connection:
    # FastAPI may open the connection in one thread and use it in another, one after the other.
    db = sqlite3.connect(folder / "nursery.db", check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def prepare(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "nursery.db").exists():
        return
    db = connect(folder)
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO plants (name, category, price, published) VALUES (?, ?, ?, ?)", PLANTS)
    db.executemany("INSERT INTO growers (name, phone) VALUES (?, ?)", GROWERS)
    db.commit()
    db.close()


def open_database(request: Request) -> Iterator[sqlite3.Connection]:
    db = connect(request.app.state.folder)
    try:
        yield db
    finally:
        db.close()


Database = Annotated[sqlite3.Connection, Depends(open_database)]
