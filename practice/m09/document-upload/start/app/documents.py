"""Receive, list, deliver and delete documents. This file has defects on purpose."""
import mimetypes
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse

from app.database import Database
from app.people import Person

router = APIRouter()


@router.post("/documents", status_code=201)
async def receive(request: Request, db: Database, person: Person, name: Annotated[str, Query(max_length=100)]) -> dict[str, int]:
    """The body of the request is the document, and its name comes in the address."""
    stored = (request.app.state.folder / "files" / name).resolve()
    if not stored.is_relative_to(request.app.state.folder.resolve()):
        # This is not the fix. It is a limit of the exercise, so that a try never touches a file of yours.
        raise HTTPException(400, "The exercise never writes outside its folder of data")
    content = await request.body()
    stored.write_bytes(content)
    if len(content) > request.app.state.largest:
        raise HTTPException(413, "The document is too large")
    kind = mimetypes.MimeTypes().guess_type(name)[0] or "application/octet-stream"
    row = db.execute("INSERT INTO documents (person, name, type, size, stored) VALUES (?, ?, ?, ?, ?) RETURNING id",
                     (person, name, kind, len(content), str(stored))).fetchone()
    db.commit()
    return {"id": row["id"]}


@router.get("/documents")
def every(db: Database, person: Person) -> list[dict[str, str | int]]:
    return [dict(row) for row in db.execute("SELECT id, name, type, size FROM documents WHERE person = ? ORDER BY id", (person,))]


@router.get("/documents/{document_id}")
def deliver(db: Database, person: Person, document_id: int) -> Response:
    row = db.execute("SELECT * FROM documents WHERE id = ? AND person = ?", (document_id, person)).fetchone()
    if row is None:
        raise HTTPException(404, "No such document")
    return FileResponse(row["stored"], media_type=row["type"])


@router.delete("/documents/{document_id}", status_code=204)
def delete(db: Database, person: Person, document_id: int) -> None:
    done = db.execute("DELETE FROM documents WHERE id = ? AND person = ?", (document_id, person))
    if done.rowcount == 0:
        raise HTTPException(404, "No such document")
    db.commit()
