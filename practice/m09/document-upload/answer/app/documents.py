"""Receive, list, deliver and delete documents."""
import secrets
import sqlite3
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse

from app.database import Database
from app.people import Person

router = APIRouter()
# The first bytes of each kind that the accountant needs, its type and the ends that its name may have.
KINDS = [
    (b"%PDF-", "application/pdf", (".pdf",)),
    (b"\x89PNG\r\n\x1a\n", "image/png", (".png",)),
    (b"\xff\xd8\xff", "image/jpeg", (".jpg", ".jpeg")),
]


def kind_of(beginning: bytes, name: str) -> str:
    """The content decides, and the name has to agree, because it chooses the program that opens the file."""
    for first, kind, ends in KINDS:
        if beginning.startswith(first) and name.lower().endswith(ends):
            return kind
    raise HTTPException(415, "Send a PDF, PNG or JPEG document, with a name that says so")


def check_quota(request: Request, db: sqlite3.Connection, person: str, size: int) -> None:
    number, used = db.execute("SELECT COUNT(*), COALESCE(SUM(size), 0) FROM documents WHERE person = ?", (person,)).fetchone()
    if number >= request.app.state.most or used + size > request.app.state.space:
        raise HTTPException(409, "There is no space left. Delete a document first")


async def write(request: Request, path: Path, name: str) -> tuple[str, int]:
    """Write each piece as it arrives, and stop at the first one that is too much. Return the type and the size."""
    size, beginning = 0, b""
    with path.open("xb") as file:
        async for piece in request.stream():
            size += len(piece)
            if size > request.app.state.largest:
                raise HTTPException(413, "The document is too large")
            beginning = (beginning + piece[:8])[:8]
            file.write(piece)
    return kind_of(beginning, name), size


@router.post("/documents", status_code=201)
async def receive(request: Request, db: Database, person: Person,
                  name: Annotated[str, Query(min_length=1, max_length=100)]) -> dict[str, int]:
    """The body of the request is the document, and its name comes in the address."""
    if not name.isprintable():
        raise HTTPException(422, "The name has characters that nobody can see")
    # Whoever is already full does not send a megabyte to discover it.
    check_quota(request, db, person, 0)
    # The name of the visitor is only a text of the table. The disk receives a name of ours.
    stored = secrets.token_hex(16)
    path = request.app.state.folder / "files" / stored
    try:
        kind, size = await write(request, path, name)
        # The quota again, now with the size, and in the same transaction as the new line: another upload of the
        # same person may have ended while this one was arriving.
        db.execute("BEGIN IMMEDIATE")
        check_quota(request, db, person, size)
        row = db.execute("INSERT INTO documents (person, name, type, size, stored) VALUES (?, ?, ?, ?, ?) RETURNING id",
                         (person, name, kind, size, stored)).fetchone()
        db.commit()
    except BaseException:
        # Also when the visitor goes away in the middle. Without a line in the table, nobody would find this file.
        path.unlink(missing_ok=True)
        raise
    return {"id": row["id"]}


@router.get("/documents")
def every(db: Database, person: Person) -> list[dict[str, str | int]]:
    return [dict(row) for row in db.execute("SELECT id, name, type, size FROM documents WHERE person = ? ORDER BY id", (person,))]


@router.get("/documents/{document_id}")
def deliver(request: Request, db: Database, person: Person, document_id: int) -> Response:
    row = db.execute("SELECT * FROM documents WHERE id = ? AND person = ?", (document_id, person)).fetchone()
    if row is None:
        raise HTTPException(404, "No such document")
    # With a filename, the answer is an attachment. FileResponse encodes the name, so it cannot write another header.
    return FileResponse(request.app.state.folder / "files" / row["stored"], media_type=row["type"], filename=row["name"],
                        headers={"X-Content-Type-Options": "nosniff"})


@router.delete("/documents/{document_id}", status_code=204)
def delete(request: Request, db: Database, person: Person, document_id: int) -> None:
    row = db.execute("DELETE FROM documents WHERE id = ? AND person = ? RETURNING stored", (document_id, person)).fetchone()
    if row is None:
        raise HTTPException(404, "No such document")
    db.commit()
    (request.app.state.folder / "files" / row["stored"]).unlink(missing_ok=True)
