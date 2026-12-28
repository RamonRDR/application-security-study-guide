"""The routes of the repairs. They ask app/store.py for a repair and never ask the database."""
import csv
import io
from datetime import date
from typing import Literal

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field

from app.people import Asking
from app.store import Reachable

router = APIRouter()
Repair = dict[str, str | int | None]
COLUMNS = ["id", "customer", "bicycle", "price", "status"]


class Note(BaseModel):
    note: str = Field(max_length=200)


class Pickup(BaseModel):
    repairs: list[int] = Field(min_length=1, max_length=20)
    day: date


class Status(BaseModel):
    status: Literal["waiting", "ready"]


@router.get("/repairs")
def every(repairs: Reachable, status: str | None = None, customer: str | None = None) -> list[Repair]:
    return [dict(row) for row in repairs.search(status, customer)]


@router.get("/repairs.csv")
def file(repairs: Reachable) -> Response:
    text = io.StringIO()
    lines = csv.writer(text)
    lines.writerow(COLUMNS)
    lines.writerows([row[column] for column in COLUMNS] for row in repairs.search())
    return Response(text.getvalue(), media_type="text/csv")


@router.get("/repairs/{repair_id}")
def one(repairs: Reachable, repair_id: int) -> Repair:
    return dict(repairs.find(repair_id))


@router.patch("/repairs/{repair_id}")
def write_note(repairs: Reachable, repair_id: int, body: Note) -> Repair:
    repairs.write_note(repair_id, body.note)
    repairs.db.commit()
    return dict(repairs.find(repair_id))


@router.post("/repairs/{repair_id}/cancel")
def cancel(repairs: Reachable, repair_id: int) -> Repair:
    # The page of the shop still sends the name of the customer. Nothing here reads it.
    if repairs.find(repair_id)["status"] != "waiting":
        raise HTTPException(409, "Only a repair that waits can be cancelled")
    repairs.set_status(repair_id, "cancelled")
    repairs.db.commit()
    return dict(repairs.find(repair_id))


@router.post("/pickups")
def pick_up(repairs: Reachable, body: Pickup) -> dict[str, list[int]]:
    """One visit to the shop may take several bicycles. Either all of them are booked or none is."""
    for repair_id in body.repairs:
        if repairs.find(repair_id)["status"] != "ready":
            raise HTTPException(409, "Repair %d is not ready" % repair_id)
        repairs.set_pickup(repair_id, body.day.isoformat())
    repairs.db.commit()
    return {"repairs": body.repairs}


@router.post("/repairs/{repair_id}/status")
def change_status(repairs: Reachable, person: Asking, repair_id: int, body: Status) -> Repair:
    if person.role != "shop":
        raise HTTPException(403, "Only the shop changes the status")
    repairs.set_status(repair_id, body.status)
    repairs.db.commit()
    return dict(repairs.find(repair_id))
