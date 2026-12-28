# Paths That Escape

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Prove a path that leaves the folder and keep every file inside it

## Prerequisites

[Receiving Files](../receiving-files/README.md), with the two documents that you sent. Optional: [pathlib](https://github.com/RamonRDR/python-study-guide/blob/v2.1.0/standard-library/01-pathlib/README.md) in the Python guide.

## Concepts

`read_document` joins the folder of the order and the name that came in the address. Two dots mean "the folder above", so `../../stockgate.db` leaves the documents and reaches the database, with the data of every company. A whole path is worse: in Python, joining a folder and `/etc/hostname` [throws the folder away](https://docs.python.org/3/library/pathlib.html#operators).

The first fixes that people write look at the text:

- **Remove the two dots.** The whole path has none, and still leaves.
- **Check that the path begins with the folder.** `documents/1/../../stockgate.db` does begin with it.

What works is to ask where the path really ends: `resolve()` follows the dots and the links, and then `is_relative_to()` says if the result is inside. Both are needed, in this order.

There is a stronger idea: the text of the visitor never becomes a path. The portal gives each file a random name. A table keeps the name that people see, and a name that does not exist there is only a 404. Names that a system treats in a special way, such as `NUL` on Windows, also stop mattering. The cost is one more table, and the old documents have to move.

## Examples

The proof, in `tests/test_security.py`:

```python
def test_a_name_is_never_a_path(portal, log_in):
    ana, folder = log_in("ana"), portal.state.folder
    send(ana, "../../invoice.pdf")
    for name in ("../../stockgate.db", "..\\..\\stockgate.db", str(folder / "stockgate.db")):
        assert ana.get("/orders/1/document", params={"name": name}).status_code == 404
    assert ana.get("/orders/1/document", params={"name": "invoice.pdf"}).content == PDF
```

First, the small fix. In `read_document`, replace the comment of the flaw, the line `path =` and the check of the file:

```python
    folder = (request.app.state.folder / "documents" / str(order_id)).resolve()
    path = (folder / name).resolve()
    if not path.is_relative_to(folder) or not path.is_file():
        raise HTTPException(404, "No such document")
```

Run the tests: the flaw is closed. Keep these lines in mind for programs that must use a path from outside. Now the stronger one. In `app/documents.py`, add `import secrets` and `import sqlite3`, and put these four functions in the place of `save`:

```python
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
```

In `app/orders.py`, change the two functions and remove `HTTPException` from the import:

```python
@router.post("/orders/{order_id}/documents")
def add_document(request: Request, db: Database, mine: MyOrders, order_id: OrderId, document: UploadFile) -> Response:
    mine.find(order_id)
    # One byte more than the limit is enough to know that it is too large.
    content = document.file.read(documents.LARGEST + 1)
    documents.save(db, request.app.state.folder, order_id, document.filename or "", content)
    return go_to(f"/orders/{order_id}")


@router.get("/orders/{order_id}/document")
def read_document(request: Request, db: Database, mine: MyOrders, order_id: OrderId, name: str) -> Response:
    mine.find(order_id)
    path, kind = documents.find(db, request.app.state.folder, order_id, name)
    # `filename` makes it an attachment: the browser saves the file, and never opens it as a page of the portal.
    return FileResponse(path, media_type=kind, filename=name)
```

At the end of `order_page`, the names come from the table. These lines replace the ones of `folder`, `documents` and `return`:

```python
    names = [row["name"] for row in db.execute("SELECT name FROM documents WHERE order_id = ? ORDER BY name", (order_id,))]
    return pages.TemplateResponse(request, "order.html", {
        "person": person, "order": order, "comments": comments, "documents": names})
```

In `app/database.py`, change the import to `from app import clock, documents`, put this below `TABLES`, and change `FORMAT` to 6:

```python
DOCUMENTS = """CREATE TABLE documents (id TEXT PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders,
                        name TEXT NOT NULL, kind TEXT NOT NULL, UNIQUE (order_id, name));"""
```

The function `upgrade` has a new beginning, a new step before `if version != FORMAT`, and a new end, outside the `with`:

```python
def upgrade(connection: sqlite3.Connection, folder: Path) -> None:
    """Bring the data of an earlier stage to this one in one transaction: all of it, or nothing."""
    old: list[Path] = []
```

```python
        if version == 5:
            connection.execute(DOCUMENTS)
            old = documents.move_old(connection, folder)
            version = 6
```

```python
    # The files are not part of the transaction, so the old ones leave only after it.
    for path in old:
        path.unlink()
```

In `prepare`, call `upgrade(connection, folder)`, and use `TABLES + DOCUMENTS +` in the place of `TABLES +`. If the program stops in the middle, the old files are still there, and the next start does it again. Add the test of the move:

```python
def test_old_documents_move_without_loss(portal, log_in):
    folder = portal.state.folder / "documents" / "1"
    folder.mkdir()
    (folder / "invoice.pdf").write_bytes(PDF)
    (folder / "page.html").write_bytes(PAGE)
    with closing(connect(portal.state.folder)) as db, db:
        db.execute("DROP TABLE documents")
        db.execute("PRAGMA user_version = 5")
    prepare(portal.state.folder)
    ana = log_in("ana")
    old = [ana.get("/orders/1/document", params={"name": name}) for name in ("invoice.pdf", "page.html")]
    assert [answer.content for answer in old] == [PDF, PAGE]
    assert [answer.headers["content-type"] for answer in old] == ["application/pdf", "application/octet-stream"]
    assert not list(folder.iterdir())
```

Your test `test_an_old_password_is_protected_before_the_login` builds data of an earlier stage, which had no such table. Add this line to it, above the one of `PRAGMA user_version = 3`:

```python
        db.execute("DROP TABLE documents")
```

Run the tests. Then stop the portal, make a copy of your data, and start it again:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py file-outside-the-folder
cp -r data data-before
python -m app
```

## Expected results

Before the fix, the portal sends the database:

```text
E           AssertionError: assert 200 == 404
```

After it, the tests pass, and the checker finds no problem. Order 1 still shows its two documents. In `data/documents`, each one has now a name such as this, and the folder `1` is empty:

```text
5f04cc53edf85eff1ec36defd3e10b13
```

When you have checked the documents, delete `data-before`.

## Common errors

"table documents already exists": the line `DROP TABLE documents` is missing in a test that builds old data. "missing 1 required positional argument: 'folder'": `prepare` still calls `upgrade` without it. Calling `is_relative_to` without `resolve`: it compares texts and does not understand the two dots. Deleting the old files inside the transaction: if it fails, the table goes back and the files do not.

## Safety

The proof reads the database of your own practice, and nothing else is needed. Do not collect other files of the machine to make it look worse. In a real report, one harmless file outside the folder is enough.

## Guided activity

1. A colleague resolves the path and then writes `str(path).startswith(str(folder))`. With the folder `documents/1`, find a path that passes and should not. When does it matter in a portal with many orders?
2. In which order does `keep` write the row and the file? Say what stays behind if the disk is full at the second step, and what would stay with the opposite order.
3. The identifier of the file is random and long. May the portal now offer `/documents/IDENTIFIER` without asking who is there?

Compare with the [answer](../answers/README.md#paths-that-escape).

## Summary

A name from outside can be a path. If you must use it, resolve it first and then check that it is inside. Better, choose the name of the file yourself and keep the other one as a text in a table. Move old data in steps that can be repeated, and delete the old copy last.

## Navigation

[Guide](../../../README.md) · [Previous: Receiving Files](../receiving-files/README.md) · [Next: Archives and Their Contents](../archives-and-their-contents/README.md)
