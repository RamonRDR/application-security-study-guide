"""Orders, comments, prices and documents."""
import re
from typing import Annotated, Literal

from fastapi import APIRouter, Form, HTTPException, Path, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response

from app.access import Person
from app.database import Database
from app.pages import go_to, pages
from app.store import SORTS, MyOrders

router = APIRouter()
# The largest whole number that SQLite keeps. Anything outside these limits is refused with 422.
OrderId = Annotated[int, Path(ge=1, le=2**63 - 1)]


def only_name(filename: str) -> str:
    """Drop folders and Windows drives (`C:`), so that no practice file is written outside its folder."""
    name = re.split(r"[/\\:]", filename)[-1]
    return "document" if name in ("", ".", "..") else name


@router.get("/orders", response_class=HTMLResponse)
def orders(request: Request, mine: MyOrders, person: Person,
           search: Annotated[str, Query(max_length=100)] = "",
           sort: Literal["number", "item", "price"] = "number") -> Response:
    return pages.TemplateResponse(request, "orders.html", {
        "person": person, "orders": mine.search(search, sort), "search": search, "sort": sort, "sorts": SORTS})


@router.get("/orders/{order_id}", response_class=HTMLResponse)
def order_page(request: Request, db: Database, mine: MyOrders, person: Person, order_id: OrderId) -> Response:
    order = mine.find(order_id)
    comments = db.execute("SELECT * FROM comments WHERE order_id = ? ORDER BY id", (order_id,)).fetchall()
    folder = request.app.state.folder / "documents" / str(order_id)
    documents = sorted(path.name for path in folder.iterdir()) if folder.exists() else []
    return pages.TemplateResponse(request, "order.html", {
        "person": person, "order": order, "comments": comments, "documents": documents})


@router.post("/orders/{order_id}/comments")
def comment(db: Database, mine: MyOrders, person: Person, order_id: OrderId,
            text: Annotated[str, Form(max_length=1000)]) -> Response:
    mine.find(order_id)
    db.execute("INSERT INTO comments (order_id, author, text) VALUES (?, ?, ?)", (order_id, person["name"], text))
    return go_to(f"/orders/{order_id}")


@router.post("/orders/{order_id}/price")
def change_price(mine: MyOrders, order_id: OrderId, price: Annotated[int, Form(ge=1, le=10**9)]) -> Response:
    mine.change_price(order_id, price)
    return go_to(f"/orders/{order_id}")


@router.post("/orders/{order_id}/approval")
def approve(mine: MyOrders, order_id: OrderId, price: Annotated[int, Form(ge=1, le=10**9)]) -> Response:
    mine.approve(order_id, price)
    return go_to(f"/orders/{order_id}")


@router.post("/orders/{order_id}/documents")
def add_document(request: Request, mine: MyOrders, order_id: OrderId, document: UploadFile) -> Response:
    mine.find(order_id)
    folder = request.app.state.folder / "documents" / str(order_id)
    folder.mkdir(exist_ok=True)
    # PLANTED FLAW: page-sent-as-a-document (it accepts any type, and the browser opens it)
    (folder / only_name(document.filename or "")).write_bytes(document.file.read())
    return go_to(f"/orders/{order_id}")


@router.get("/orders/{order_id}/document")
def read_document(request: Request, mine: MyOrders, order_id: OrderId, name: str) -> Response:
    mine.find(order_id)
    # PLANTED FLAW: file-outside-the-folder
    path = request.app.state.folder / "documents" / str(order_id) / name
    if not path.is_file():
        raise HTTPException(404, "No such document")
    return FileResponse(path)
