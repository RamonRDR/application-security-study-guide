"""The password reset. Its parts are missing on purpose: write them."""
import sqlite3

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from pydantic import BaseModel, Field

from app import database
from app.database import Database
from app.outbox import Outbox

router = APIRouter()
ANSWER = {"message": "If this name exists, a link is on its way"}


class Name(BaseModel):
    name: str = Field(max_length=100)


def ask(db: sqlite3.Connection, name: str) -> None:
    """Write down that somebody asked for a link. Every name causes the same work."""
    raise HTTPException(501, "Not written yet")


def deliver(db: sqlite3.Connection, outbox: Outbox, now: float) -> None:
    """Send the links that were asked for. It runs after the answer, so nobody can measure it."""


def deliver_later(request: Request) -> None:
    """The connection of the request may already be closed, so the work after the answer opens its own."""
    db = database.connect(request.app.state.folder)
    try:
        deliver(db, request.app.state.outbox, request.app.state.clock())
    finally:
        db.close()


@router.post("/reset/request", status_code=202)
def request_link(request: Request, db: Database, body: Name, later: BackgroundTasks) -> dict[str, str]:
    ask(db, body.name)
    later.add_task(deliver_later, request)
    return ANSWER


# Missing: POST /reset/confirm and POST /reset/password.
