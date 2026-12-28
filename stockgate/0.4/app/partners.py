"""What the portal exchanges with other systems."""
import urllib.request
from typing import Annotated, Literal

from fastapi import APIRouter, Form, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, Field

from app.access import Person
from app.database import Database
from app.orders import OrderId
from app.pages import pages
from app.store import MyOrders, every_order, record_delivery

# PLANTED FLAW: key-in-the-code
FEED_KEY = "practice-feed-key"
router = APIRouter()


@router.get("/feed/orders")
def feed(db: Database, x_feed_key: Annotated[str, Header()] = "") -> list[dict[str, str | int]]:
    """The accounting system of the company reads every order here."""
    if x_feed_key != FEED_KEY:
        raise HTTPException(401, "Wrong key")
    return [dict(row) for row in every_order(db)]


class Delivery(BaseModel):
    order: int = Field(ge=1, le=2**63 - 1)
    status: Literal["sent", "delivered"]


@router.post("/webhooks/deliveries")
def delivery(db: Database, notice: Delivery) -> dict[str, str]:
    """The carrier calls this address when a delivery changes."""
    # PLANTED FLAW: notice-without-a-signature
    record_delivery(db, notice.order, notice.status)
    return {"status": "received"}


@router.post("/orders/{order_id}/tracking", response_class=HTMLResponse)
def tracking(request: Request, mine: MyOrders, person: Person, order_id: OrderId,
             address: Annotated[str, Form()]) -> Response:
    """Show the tracking page of the carrier inside the portal."""
    order = mine.find(order_id)
    # PLANTED FLAW: address-inside-the-network (the server opens any address that the person types)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(address, timeout=5) as page:
            text = page.read(20_000).decode(errors="replace")
    except (OSError, ValueError):
        raise HTTPException(400, "The address does not answer") from None
    return pages.TemplateResponse(request, "tracking.html", {"person": person, "order": order, "text": text})
