"""What the portal exchanges with other systems."""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Form, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, Field, ValidationError

from app.access import Person
from app.database import Database
from app.limits import OUTGOING
from app.orders import OrderId
from app.outgoing import Refused, read_page
from app.pages import pages
from app.settings import FEED_KEYS, is_one_of, keys
from app.signatures import is_new, signed_notice
from app.store import MyOrders, every_order, record_delivery

router = APIRouter()


@router.get("/feed/orders")
def feed(db: Database, x_feed_key: Annotated[str, Header()] = "") -> list[dict[str, str | int]]:
    """The accounting system of the company reads every order here."""
    if not is_one_of(x_feed_key, keys(FEED_KEYS)):
        raise HTTPException(401, "Wrong key")
    return [dict(row) for row in every_order(db)]


class Delivery(BaseModel):
    order: int = Field(ge=1, le=2**63 - 1)
    status: Literal["sent", "delivered"]


@router.post("/webhooks/deliveries")
def delivery(db: Database, signed: Annotated[tuple[str, bytes], Depends(signed_notice)]) -> dict[str, str]:
    """The carrier calls this address when a delivery changes."""
    identifier, body = signed
    try:
        notice = Delivery.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422, "The notice needs an order and a status") from None
    if not is_new(db, identifier):
        # The carrier did not receive our first answer. The work is done, so it can stop trying.
        return {"status": "already received"}
    record_delivery(db, notice.order, notice.status)
    return {"status": "received"}


@router.post("/orders/{order_id}/tracking", response_class=HTMLResponse)
def tracking(request: Request, db: Database, mine: MyOrders, person: Person, order_id: OrderId,
             address: Annotated[str, Form(max_length=2000)]) -> Response:
    """Show the tracking page of the carrier inside the portal, as text."""
    order = mine.find(order_id)
    # Give the database back before the call. While this request holds it, nobody else can write.
    db.commit()
    try:
        with OUTGOING.one():
            text = read_page(address)
    except Refused as refusal:
        raise HTTPException(400, str(refusal)) from None
    return pages.TemplateResponse(request, "tracking.html", {"person": person, "order": order, "text": text})
