"""Documents: checked by their content, kept under a random name and always sent as a file to save."""
import re
import secrets
import sqlite3
from pathlib import Path

from fastapi import HTTPException

LARGEST = 5 * 1024 * 1024
MOST = 20
# How each kind begins, and the ends that its name may have.
KINDS = {
    "application/pdf": (b"%PDF-", (".pdf",)),
    "image/png": (b"\x89PNG\r\n\x1a\n", (".png",)),
    "image/jpeg": (b"\xff\xd8\xff", (".jpg", ".jpeg")),
}
# A document of an earlier stage may be of any kind. This one says only "bytes".
UNKNOWN = "application/octet-stream"


def shown_name(filename: str) -> str:
    """The name that people see. It is only a text: no file of the server is called like this."""
    name = re.split(r"[/\\:]", filename)[-1].strip()
    if not 1 <= len(name) <= 100 or not name.isprintable():
        raise HTTPException(422, "The name of the document needs 1 to 100 common characters")
    return name


def kind_of(content: bytes, name: str) -> str | None:
    """The content decides. The type that the browser sent is not even read, because the visitor writes it."""
    for kind, (start, ends) in KINDS.items():
        if content.startswith(start) and name.lower().endswith(ends):
            return kind
    return None


def save(db: sqlite3.Connection, folder: Path, order_id: int, filename: str, content: bytes) -> None:
    name = shown_name(filename)
    if len(content) > LARGEST:
        raise HTTPException(413, "The document is larger than 5 MB")
    kind = kind_of(content, name)
    if kind is None:
        raise HTTPException(415, "Send a PDF, PNG or JPEG file, with the right end in its name")
    found = [row["name"] for row in db.execute("SELECT name FROM documents WHERE order_id = ?", (order_id,))]
    if len(found) >= MOST:
        raise HTTPException(409, f"This order already has {MOST} documents")
    if name in found:
        raise HTTPException(409, "This order already has a document with this name")
    keep(db, folder, order_id, name, kind, content)


def keep(db: sqlite3.Connection, folder: Path, order_id: int, name: str, kind: str, content: bytes) -> None:
    identifier = secrets.token_hex(16)
    db.execute("INSERT INTO documents (id, order_id, name, kind) VALUES (?, ?, ?, ?)",
               (identifier, order_id, name, kind))
    (folder / "documents" / identifier).write_bytes(content)


def find(db: sqlite3.Connection, folder: Path, order_id: int, name: str) -> tuple[Path, str]:
    """Return the file and its kind. The name of the visitor is compared in the table, and never becomes a path."""
    row = db.execute("SELECT id, kind FROM documents WHERE order_id = ? AND name = ?", (order_id, name)).fetchone()
    if row is None:
        raise HTTPException(404, "No such document")
    return folder / "documents" / row["id"], row["kind"]


def move_old(db: sqlite3.Connection, folder: Path) -> list[Path]:
    """Copy the documents of an earlier stage, which are in one folder for each order. Return the old files."""
    old = [path for path in (folder / "documents").glob("*/*") if path.parent.name.isdecimal() and path.is_file()]
    for path in old:
        content = path.read_bytes()
        keep(db, folder, int(path.parent.name), path.name, kind_of(content, path.name) or UNKNOWN, content)
    return old
