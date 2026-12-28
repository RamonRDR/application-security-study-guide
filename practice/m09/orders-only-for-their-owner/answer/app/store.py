"""The repairs that one person may reach. No other file has SQL about repairs, so no route can forget the owner."""
import sqlite3
from typing import Annotated

from fastapi import Depends, HTTPException

from app.database import Database
from app.people import Asking

# The rule is part of every command. For a customer, a repair of someone else does not exist.
REACH = "(:shop OR customer = :person)"


class Repairs:
    def __init__(self, db: Database, person: Asking) -> None:
        self.db, self.reach = db, {"shop": person.role == "shop", "person": person.name}

    def search(self, status: str | None = None, customer: str | None = None) -> list[sqlite3.Row]:
        """The filters only take lines away. They are never the rule."""
        return self.db.execute(
            f"SELECT * FROM repairs WHERE {REACH} AND (:status IS NULL OR status = :status)"
            " AND (:customer IS NULL OR customer = :customer) ORDER BY id",
            {**self.reach, "status": status, "customer": customer}).fetchall()

    def find(self, repair_id: int) -> sqlite3.Row:
        repair: sqlite3.Row | None = self.db.execute(
            f"SELECT * FROM repairs WHERE {REACH} AND id = :id", {**self.reach, "id": repair_id}).fetchone()
        if repair is None:
            raise HTTPException(404, "No such repair")
        return repair

    def write_note(self, repair_id: int, note: str) -> None:
        self._change("note = :value", repair_id, note)

    def set_status(self, repair_id: int, status: str) -> None:
        self._change("status = :value", repair_id, status)

    def set_pickup(self, repair_id: int, day: str) -> None:
        self._change("pickup = :value", repair_id, day)

    def _change(self, what: str, repair_id: int, value: str) -> None:
        """`what` is always a text of this file. The caller commits when everything went well."""
        self.find(repair_id)
        self.db.execute(f"UPDATE repairs SET {what} WHERE {REACH} AND id = :id", {**self.reach, "id": repair_id, "value": value})


Reachable = Annotated[Repairs, Depends(Repairs)]
