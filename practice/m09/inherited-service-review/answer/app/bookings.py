"""Who has each room, and when."""
import logging
import random
import sqlite3
from datetime import date

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.access import Member
from app.database import Database

router = APIRouter()
log = logging.getLogger("rooms")
ALL = "SELECT bookings.*, members.name AS by, company FROM bookings JOIN members ON members.id = member"


class Move(BaseModel):
    hour: int = Field(ge=8, le=20)


class Booking(Move):
    room: int
    day: date


@router.get("/rooms/{room}/calendar")
def calendar(db: Database, member: Member, room: int, day: date) -> list[dict[str, str | int]]:
    """Every member sees which hours are taken, and by whom, to talk about a change."""
    # The columns are listed. The code of the door is only for who booked.
    return [{field: row[field] for field in ("id", "hour", "by", "company")}
            for row in db.execute(ALL + " WHERE room = ? AND day = ? ORDER BY hour", (room, day.isoformat()))]


@router.get("/bookings")
def mine(db: Database, member: Member) -> list[dict[str, str | int]]:
    """The own bookings, with the code of the door."""
    return [dict(row) for row in db.execute(ALL + " WHERE member = ? ORDER BY day, hour", (member["id"],))]


@router.post("/bookings", status_code=201)
def book(db: Database, member: Member, body: Booking) -> dict[str, int | str]:
    code = str(random.randint(1000, 9999))
    try:
        row = db.execute("INSERT INTO bookings (room, day, hour, member, door_code) VALUES (?, ?, ?, ?, ?) RETURNING id",
                         (body.room, body.day.isoformat(), body.hour, member["id"], code)).fetchone()
    except sqlite3.IntegrityError:
        raise HTTPException(409, "This hour is taken") from None
    db.commit()
    log.warning("%s booked room %d, door code %s", member["name"], body.room, code)
    return {"id": row["id"], "door_code": code}


@router.patch("/bookings/{booking}", status_code=204)
def move(db: Database, member: Member, booking: int, body: Move) -> None:
    try:
        done = db.execute("UPDATE bookings SET hour = ? WHERE id = ? AND (member = ? OR ? = 'manager')",
                          (body.hour, booking, member["id"], member["role"]))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "This hour is taken") from None
    if done.rowcount == 0:
        raise HTTPException(404, "No such booking")
    db.commit()


@router.delete("/bookings/{booking}", status_code=204)
def cancel(db: Database, member: Member, booking: int) -> None:
    done = db.execute("DELETE FROM bookings WHERE id = ? AND (member = ? OR ? = 'manager')", (booking, member["id"], member["role"]))
    if done.rowcount == 0:
        raise HTTPException(404, "No such booking")
    db.commit()
