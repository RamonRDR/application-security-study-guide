"""The routes of the repairs. This file has defects on purpose."""
import csv
import io
import sqlite3
from datetime import date
from typing import Literal

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field

from app.database import Database
from app.people import Asking

router = APIRouter()
Repair = dict[str, str | int | None]


class Note(BaseModel):
    note: str = Field(max_length=200)


class Cancellation(BaseModel):
    customer: str


class Pickup(BaseModel):
    repairs: list[int] = Field(min_length=1, max_length=20)
    day: date


class Status(BaseModel):
    status: Literal["waiting", "ready"]


def find(db: sqlite3.Connection, repair_id: int) -> sqlite3.Row:
    repair: sqlite3.Row | None = db.execute("SELECT * FROM repairs WHERE id = ?", (repair_id,)).fetchone()
    if repair is None:
        raise HTTPException(404, "No such repair")
    return repair


@router.get("/repairs")
def every(db: Database, person: Asking, status: str | None = None, customer: str | None = None) -> list[Repair]:
    if customer is None and person.role != "shop":
        customer = person.name
    query = "SELECT * FROM repairs WHERE (:status IS NULL OR status = :status) AND (:customer IS NULL OR customer = :customer)"
    return [dict(row) for row in db.execute(query + " ORDER BY id", {"status": status, "customer": customer})]


@router.get("/repairs.csv")
def file(db: Database, person: Asking) -> Response:
    text = io.StringIO()
    lines = csv.writer(text)
    lines.writerow(["id", "customer", "bicycle", "price", "status"])
    lines.writerows(tuple(row) for row in db.execute("SELECT id, customer, bicycle, price, status FROM repairs ORDER BY id"))
    return Response(text.getvalue(), media_type="text/csv")


@router.get("/repairs/{repair_id}")
def one(db: Database, person: Asking, repair_id: int) -> Repair:
    return dict(find(db, repair_id))


@router.patch("/repairs/{repair_id}")
def write_note(db: Database, person: Asking, repair_id: int, body: Note) -> Repair:
    db.execute("UPDATE repairs SET note = ? WHERE id = ?", (body.note, repair_id))
    db.commit()
    repair = find(db, repair_id)
    if person.role != "shop" and repair["customer"] != person.name:
        raise HTTPException(404, "No such repair")
    return dict(repair)


@router.post("/repairs/{repair_id}/cancel")
def cancel(db: Database, person: Asking, repair_id: int, body: Cancellation) -> Repair:
    if person.role != "shop" and body.customer != person.name:
        raise HTTPException(403, "This repair is not yours")
    if find(db, repair_id)["status"] != "waiting":
        raise HTTPException(409, "Only a repair that waits can be cancelled")
    db.execute("UPDATE repairs SET status = 'cancelled' WHERE id = ?", (repair_id,))
    db.commit()
    return dict(find(db, repair_id))


@router.post("/pickups")
def pick_up(db: Database, person: Asking, body: Pickup) -> dict[str, list[int]]:
    """One visit to the shop may take several bicycles."""
    first = find(db, body.repairs[0])
    if person.role != "shop" and first["customer"] != person.name:
        raise HTTPException(404, "No such repair")
    for repair_id in body.repairs:
        if find(db, repair_id)["status"] != "ready":
            raise HTTPException(409, "Repair %d is not ready" % repair_id)
        db.execute("UPDATE repairs SET pickup = ? WHERE id = ?", (body.day.isoformat(), repair_id))
    db.commit()
    return {"repairs": body.repairs}


@router.post("/repairs/{repair_id}/status")
def change_status(db: Database, person: Asking, repair_id: int, body: Status) -> Repair:
    if person.role != "shop":
        raise HTTPException(403, "Only the shop changes the status")
    find(db, repair_id)
    db.execute("UPDATE repairs SET status = ? WHERE id = ?", (body.status, repair_id))
    db.commit()
    return dict(find(db, repair_id))
