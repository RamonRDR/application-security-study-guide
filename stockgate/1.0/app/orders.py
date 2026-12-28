"""The pages of the orders, with their comments, prices and documents."""
from typing import Annotated, Literal

from fastapi import APIRouter, Form, Path, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response

from app import documents
from app.access import Person
from app.database import Database
from app.events import record
from app.pages import go_to, pages
from app.store import SORTS, MyOrders

router = APIRouter()
# The largest whole number that SQLite keeps. Anything outside these limits is refused with 422.
OrderId = Annotated[int, Path(ge=1, le=2**63 - 1)]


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
    names = [row["name"] for row in db.execute("SELECT name FROM documents WHERE order_id = ? ORDER BY name", (order_id,))]
    return pages.TemplateResponse(request, "order.html", {
        "person": person, "order": order, "comments": comments, "documents": names})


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
def approve(request: Request, mine: MyOrders, order_id: OrderId, price: Annotated[int, Form(ge=1, le=10**9)]) -> Response:
    mine.approve(order_id, price)
    record(request, "price_approved", order=order_id, price=price)
    return go_to(f"/orders/{order_id}")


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
