"""The SQLite file, its tables and the fictional data of the practice."""
import hashlib
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, Request

# The number of the tables. It changes when they change, so that old practice data is not misread.
FORMAT = 3
TABLES = """
CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, company TEXT NOT NULL,
                     role TEXT NOT NULL, phone TEXT NOT NULL, greeting TEXT NOT NULL, password TEXT NOT NULL,
                     second_factor TEXT, new_second_factor TEXT, last_step INTEGER NOT NULL DEFAULT 0);
CREATE TABLE sessions (id TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people,
                       started INTEGER NOT NULL, seen INTEGER NOT NULL);
CREATE TABLE tries (name TEXT NOT NULL, address TEXT NOT NULL, at INTEGER NOT NULL);
CREATE TABLE reset_codes (code TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people,
                          expires INTEGER NOT NULL);
CREATE TABLE mail (id INTEGER PRIMARY KEY, person INTEGER NOT NULL REFERENCES people, text TEXT NOT NULL);
CREATE TABLE orders (id INTEGER PRIMARY KEY, company TEXT NOT NULL, item TEXT NOT NULL,
                     price INTEGER NOT NULL, status TEXT NOT NULL);
CREATE TABLE comments (id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders,
                       author TEXT NOT NULL, text TEXT NOT NULL);
"""
# Practice passwords. They are public and protect nothing.
PEOPLE = [
    (1, "carla", "Nortefrio", "staff", "555-0100", "Hello, {{ company }}!", "carla-practice"),
    (2, "ana", "Serra Azul", "supplier", "555-0101", "Hello, {{ company }}!", "ana-practice"),
    (3, "bruno", "Vale Verde", "supplier", "555-0102", "Hello, {{ company }}!", "bruno-practice"),
]
ORDERS = [
    (1, "Serra Azul", "Paper boxes", 12000, "approved"),
    (2, "Serra Azul", "Packing tape", 3500, "open"),
    (3, "Vale Verde", "Wooden pallets", 48000, "approved"),
    (4, "Vale Verde", "Labels", 1900, "open"),
]


def hash_password(password: str) -> str:
    # PLANTED FLAW: fast-password-hash
    return hashlib.sha256(password.encode()).hexdigest()


def connect(folder: Path) -> sqlite3.Connection:
    # Each request has its own connection. FastAPI may open and close it in different threads.
    connection = sqlite3.connect(folder / "stockgate.db", check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def prepare(folder: Path) -> None:
    """Create the tables and the fictional data the first time."""
    exists = (folder / "stockgate.db").exists()
    connection = connect(folder)
    try:
        if exists:
            if connection.execute("PRAGMA user_version").fetchone()[0] != FORMAT:
                raise RuntimeError(f"{folder} has the data of another stage. Delete this folder and start again")
            return
        connection.executescript(TABLES + f"PRAGMA user_version = {FORMAT};")
        people = [(*person[:-1], hash_password(person[-1])) for person in PEOPLE]
        connection.executemany("INSERT INTO people (id, name, company, role, phone, greeting, password)"
                               " VALUES (?, ?, ?, ?, ?, ?, ?)", people)
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", ORDERS)
        connection.commit()
    finally:
        connection.close()


def database(request: Request) -> Iterator[sqlite3.Connection]:
    """One connection for each request, saved only when the request succeeds and before the answer leaves."""
    connection = connect(request.app.state.folder)
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


Database = Annotated[sqlite3.Connection, Depends(database, scope="function")]
