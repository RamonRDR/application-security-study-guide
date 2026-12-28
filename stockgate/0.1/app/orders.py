"""Orders, comments, prices and documents."""
import re
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response

from app.access import Database, Person
from app.pages import go_to, pages

router = APIRouter()


def find_order(db: sqlite3.Connection, order_id: int, person: sqlite3.Row) -> sqlite3.Row:
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None:
        raise HTTPException(404, "No such order")
    # PLANTED FLAW: order-of-another-company (it never compares the order with the person)
    return order


def only_name(filename: str) -> str:
    """Drop folders and Windows drives (`C:`), so that no practice file is written outside its folder."""
    name = re.split(r"[/\\:]", filename)[-1]
    return "document" if name in ("", ".", "..") else name


@router.get("/orders", response_class=HTMLResponse)
def orders(request: Request, db: Database, person: Person, search: str = "") -> Response:
    rule = "1 = 1" if person["role"] == "staff" else "company = :company"
    # PLANTED FLAW: sql-in-the-search
    query = f"SELECT * FROM orders WHERE {rule} AND item LIKE '%{search}%' ORDER BY id"
    found = db.execute(query, {"company": person["company"]}).fetchall()
    return pages.TemplateResponse(request, "orders.html", {"person": person, "orders": found, "search": search})


@router.get("/orders/{order_id}", response_class=HTMLResponse)
def order_page(request: Request, db: Database, person: Person, order_id: int) -> Response:
    order = find_order(db, order_id, person)
    comments = db.execute("SELECT * FROM comments WHERE order_id = ? ORDER BY id", (order_id,)).fetchall()
    folder = request.app.state.folder / "documents" / str(order_id)
    documents = sorted(path.name for path in folder.iterdir()) if folder.exists() else []
    return pages.TemplateResponse(request, "order.html", {
        "person": person, "order": order, "comments": comments, "documents": documents})


@router.post("/orders/{order_id}/comments")
def comment(db: Database, person: Person, order_id: int, text: Annotated[str, Form()]) -> Response:
    find_order(db, order_id, person)
    db.execute("INSERT INTO comments (order_id, author, text) VALUES (?, ?, ?)", (order_id, person["name"], text))
    return go_to(f"/orders/{order_id}")


@router.post("/orders/{order_id}/price")
def change_price(db: Database, person: Person, order_id: int, price: Annotated[int, Form(ge=1, le=10**9)]) -> Response:
    find_order(db, order_id, person)
    # PLANTED FLAW: price-changed-after-the-approval
    db.execute("UPDATE orders SET price = ? WHERE id = ?", (price, order_id))
    return go_to(f"/orders/{order_id}")


@router.post("/orders/{order_id}/documents")
def add_document(request: Request, db: Database, person: Person, order_id: int, document: UploadFile) -> Response:
    find_order(db, order_id, person)
    folder = request.app.state.folder / "documents" / str(order_id)
    folder.mkdir(exist_ok=True)
    # PLANTED FLAW: page-sent-as-a-document (it accepts any type, and the browser opens it)
    (folder / only_name(document.filename or "")).write_bytes(document.file.read())
    return go_to(f"/orders/{order_id}")


@router.get("/orders/{order_id}/document")
def read_document(request: Request, db: Database, person: Person, order_id: int, name: str) -> Response:
    find_order(db, order_id, person)
    # PLANTED FLAW: file-outside-the-folder
    path = request.app.state.folder / "documents" / str(order_id) / name
    if not path.is_file():
        raise HTTPException(404, "No such document")
    return FileResponse(path)
