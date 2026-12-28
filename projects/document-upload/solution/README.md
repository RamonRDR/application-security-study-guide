# Document Upload: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

[`app/documents.py`](../../../practice/m09/document-upload/answer/app/documents.py)

```diff
@@ -1,4 +1,6 @@
-"""Receive, list, deliver and delete documents. This file has defects on purpose."""
-import mimetypes
+"""Receive, list, deliver and delete documents."""
+import secrets
+import sqlite3
+from pathlib import Path
 from typing import Annotated
 
@@ -10,21 +12,63 @@
 
 router = APIRouter()
+# The first bytes of each kind that the accountant needs, its type and the ends that its name may have.
+KINDS = [
+    (b"%PDF-", "application/pdf", (".pdf",)),
+    (b"\x89PNG\r\n\x1a\n", "image/png", (".png",)),
+    (b"\xff\xd8\xff", "image/jpeg", (".jpg", ".jpeg")),
+]
+
+
+def kind_of(beginning: bytes, name: str) -> str:
+    """The content decides, and the name has to agree, because it chooses the program that opens the file."""
+    for first, kind, ends in KINDS:
+        if beginning.startswith(first) and name.lower().endswith(ends):
+            return kind
+    raise HTTPException(415, "Send a PDF, PNG or JPEG document, with a name that says so")
+
+
+def check_quota(request: Request, db: sqlite3.Connection, person: str, size: int) -> None:
+    number, used = db.execute("SELECT COUNT(*), COALESCE(SUM(size), 0) FROM documents WHERE person = ?", (person,)).fetchone()
+    if number >= request.app.state.most or used + size > request.app.state.space:
+        raise HTTPException(409, "There is no space left. Delete a document first")
+
+
+async def write(request: Request, path: Path, name: str) -> tuple[str, int]:
+    """Write each piece as it arrives, and stop at the first one that is too much. Return the type and the size."""
+    size, beginning = 0, b""
+    with path.open("xb") as file:
+        async for piece in request.stream():
+            size += len(piece)
+            if size > request.app.state.largest:
+                raise HTTPException(413, "The document is too large")
+            beginning = (beginning + piece[:8])[:8]
+            file.write(piece)
+    return kind_of(beginning, name), size
 
 
 @router.post("/documents", status_code=201)
-async def receive(request: Request, db: Database, person: Person, name: Annotated[str, Query(max_length=100)]) -> dict[str, int]:
+async def receive(request: Request, db: Database, person: Person,
+                  name: Annotated[str, Query(min_length=1, max_length=100)]) -> dict[str, int]:
     """The body of the request is the document, and its name comes in the address."""
-    stored = (request.app.state.folder / "files" / name).resolve()
-    if not stored.is_relative_to(request.app.state.folder.resolve()):
-        # This is not the fix. It is a limit of the exercise, so that a try never touches a file of yours.
-        raise HTTPException(400, "The exercise never writes outside its folder of data")
-    content = await request.body()
-    stored.write_bytes(content)
-    if len(content) > request.app.state.largest:
-        raise HTTPException(413, "The document is too large")
-    kind = mimetypes.MimeTypes().guess_type(name)[0] or "application/octet-stream"
-    row = db.execute("INSERT INTO documents (person, name, type, size, stored) VALUES (?, ?, ?, ?, ?) RETURNING id",
-                     (person, name, kind, len(content), str(stored))).fetchone()
-    db.commit()
+    if not name.isprintable():
+        raise HTTPException(422, "The name has characters that nobody can see")
+    # Whoever is already full does not send a megabyte to discover it.
+    check_quota(request, db, person, 0)
+    # The name of the visitor is only a text of the table. The disk receives a name of ours.
+    stored = secrets.token_hex(16)
+    path = request.app.state.folder / "files" / stored
+    try:
+        kind, size = await write(request, path, name)
+        # The quota again, now with the size, and in the same transaction as the new line: another upload of the
+        # same person may have ended while this one was arriving.
+        db.execute("BEGIN IMMEDIATE")
+        check_quota(request, db, person, size)
+        row = db.execute("INSERT INTO documents (person, name, type, size, stored) VALUES (?, ?, ?, ?, ?) RETURNING id",
+                         (person, name, kind, size, stored)).fetchone()
+        db.commit()
+    except BaseException:
+        # Also when the visitor goes away in the middle. Without a line in the table, nobody would find this file.
+        path.unlink(missing_ok=True)
+        raise
     return {"id": row["id"]}
 
@@ -36,15 +80,18 @@
 
 @router.get("/documents/{document_id}")
-def deliver(db: Database, person: Person, document_id: int) -> Response:
+def deliver(request: Request, db: Database, person: Person, document_id: int) -> Response:
     row = db.execute("SELECT * FROM documents WHERE id = ? AND person = ?", (document_id, person)).fetchone()
     if row is None:
         raise HTTPException(404, "No such document")
-    return FileResponse(row["stored"], media_type=row["type"])
+    # With a filename, the answer is an attachment. FileResponse encodes the name, so it cannot write another header.
+    return FileResponse(request.app.state.folder / "files" / row["stored"], media_type=row["type"], filename=row["name"],
+                        headers={"X-Content-Type-Options": "nosniff"})
 
 
 @router.delete("/documents/{document_id}", status_code=204)
-def delete(db: Database, person: Person, document_id: int) -> None:
-    done = db.execute("DELETE FROM documents WHERE id = ? AND person = ?", (document_id, person))
-    if done.rowcount == 0:
+def delete(request: Request, db: Database, person: Person, document_id: int) -> None:
+    row = db.execute("DELETE FROM documents WHERE id = ? AND person = ? RETURNING stored", (document_id, person)).fetchone()
+    if row is None:
         raise HTTPException(404, "No such document")
     db.commit()
+    (request.app.state.folder / "files" / row["stored"]).unlink(missing_ok=True)
```

## Verification

We ran it on Linux and sent the same three documents to both versions: a page, a PDF called `../moved.pdf`, and three million bytes. This is what the folder had afterwards:

```text
before   page.html 201, ../moved.pdf 201, big.pdf 413
         data/documents.db         8192
         data/files/page.html      17
         data/files/big.pdf        3000000
         data/moved.pdf            17

after    page.html 415, ../moved.pdf 201, big.pdf 413
         data/documents.db         8192
         data/files/ee38432491e07b90888bfa436775b717    17
```

In the first version, the PDF left its folder, and the document that was refused stayed on the disk, complete. The headers of a delivery changed too:

```text
before   content-type: text/html; charset=utf-8

after    content-type: application/pdf
         content-disposition: attachment; filename="../moved.pdf"
         x-content-type-options: nosniff
```

The checker finds 12 problems in the start and none in the solution.

## Decisions

**The disk never hears the name.** `write` receives a path that we made. There is nothing to clean, so there is nothing to forget: no `..`, no whole path, no special name of Windows, no two documents in one place. The name goes back to the visitor through `FileResponse`, which encodes it. A browser does not follow the folders in a name such as `../moved.pdf`: [RFC 6266](https://datatracker.ietf.org/doc/html/rfc6266#section-4.3) tells it not to trust them.

**The quota is asked twice.** The first time is a courtesy: who is full does not send a megabyte for nothing. The second one decides, inside the transaction that writes the line. Between the two, another document may have arrived, and this is how the checker passes the limit of a version that asks only once.

**The transaction begins late.** Opening it before the upload would also make the count right, and one customer with a slow phone would lock the database for everyone. So `BEGIN IMMEDIATE` comes when all the bytes are already here.

**One `except BaseException`.** A linter complains about it, with a good reason in most code. Here the file has to go for any exit: a refusal, a visitor who left, a server that is stopping. It cleans and raises again, so nothing is hidden.

**Rejected: trusting `Content-Length`.** It is good for refusing early, but the visitor writes it, and a document sent in pieces does not have it. The count is the only limit that cannot be argued with.

## What was left out

A PDF that begins right may attack an old reader, and nobody scans it here. The writing of a piece stops the other requests for a moment, because the route is `async` and the disk is not. With 400 customers this is small, and a large service gives the writing to other threads. The documents are not encrypted on the disk, and they have no date to leave, which matters for papers with personal data.

## Extensions

1. A file without a line in the table. Nobody can read it, and it takes space that no quota counts. A small task compares the folder with the column `stored` and deletes the files without a line that are older than one day. The age matters, because a file without a line may also be an upload that is arriving now. The other order, first the line and then the file, would leave a document in the list that does not open.
2. None of them. The size is small and the number is right. What is missing is a limit of time: a maximum for the whole upload, and for the silence between two pieces. The server in front of the application usually has both. A maximum of simultaneous uploads for each person helps too.
3. Only for `image/png` and `image/jpeg`, another route or a parameter answers with `inline`, and `nosniff` stays. The type comes from our short list, so the browser never sees a page. A PDF goes on as an attachment. A stronger step is to create a smaller copy of the photo, which also removes the place where it was taken, and to show only the copy.

---

[Guide](../../../README.md) · [Back to the project](../README.md)
