"""The only file that reads and changes orders for a person. The company is part of each query.

A function that needs an order receives `Orders`, which already knows who is asking. There is no way
to ask for an order here without saying for whom.

The scanner marks each query that joins texts. Here the joined texts come from this file and never from a
visitor, whose values go as parameters, so each one has `nosec` with the code of the rule.
"""
import re
import sqlite3
from typing import Annotated, Any

from fastapi import Depends, HTTPException

from app.access import Person
from app.database import Database

# The name of a column cannot be a parameter, so the visitor chooses a key and the code has the SQL.
SORTS = {"number": "id", "item": "item, id", "price": "price, id"}
# From which states an order may arrive at each one. A new order is open, and nothing goes back.
BEFORE = {"approved": ("open",), "sent": ("approved",), "delivered": ("approved", "sent")}


def as_text(search: str) -> str:
    """In LIKE, % and _ are wildcards. The backslash turns them into common characters."""
    return re.sub(r"([\\%_])", r"\\\1", search)


class Orders:
    """The orders that one person may reach: all of them for the staff, and one company for a supplier."""

    def __init__(self, db: Database, person: Person) -> None:
        self.db = db
        self.rule = "1 = 1" if person["role"] == "staff" else "company = :company"
        self.company = person["company"]

    def find(self, order_id: int) -> sqlite3.Row:
        """An order of another company gets the same answer as an order that does not exist."""
        order: sqlite3.Row | None = self.db.execute(
            f"SELECT * FROM orders WHERE {self.rule} AND id = :id", {"company": self.company, "id": order_id}).fetchone()  # nosec B608
        if order is None:
            raise HTTPException(404, "No such order")
        return order

    def search(self, text: str, sort: str) -> list[sqlite3.Row]:
        query = f"SELECT * FROM orders WHERE {self.rule} AND item LIKE :text ESCAPE '\\' ORDER BY {SORTS[sort]}"  # nosec B608
        return self.db.execute(query, {"company": self.company, "text": f"%{as_text(text)}%"}).fetchall()

    def change_price(self, order_id: int, price: int) -> None:
        self.find(order_id)
        self._change("price = :price", "status = 'open'", {"id": order_id, "price": price},
                     "The price was already approved")

    def approve(self, order_id: int, price: int) -> None:
        """The price is the one that the person saw. If it changed in the meantime, nobody approved the new one."""
        self.find(order_id)
        self._change("status = 'approved'", "status = 'open' AND price = :price", {"id": order_id, "price": price},
                     "The order changed. Look at it again before you approve it")

    def _change(self, new: str, condition: str, values: dict[str, Any], refusal: str) -> None:
        """Check and change in one command, so that nothing happens between the two."""
        changed = self.db.execute(f"UPDATE orders SET {new} WHERE {self.rule} AND id = :id AND {condition}",  # nosec B608
                                  {"company": self.company, **values})
        if changed.rowcount == 0:
            raise HTTPException(409, refusal)


MyOrders = Annotated[Orders, Depends(Orders)]


def every_order(db: sqlite3.Connection) -> list[sqlite3.Row]:
    """For the accounting system, which has no company. The columns are listed, so a new one does not leave."""
    return db.execute("SELECT id, company, item, price, status FROM orders ORDER BY id").fetchall()


def record_delivery(db: sqlite3.Connection, order_id: int, status: str) -> None:
    """For the carrier. An order that nobody approved cannot be on its way."""
    before = BEFORE[status]
    marks = ", ".join("?" * len(before))
    changed = db.execute(f"UPDATE orders SET status = ? WHERE id = ? AND status IN ({marks})",  # nosec B608
                         (status, order_id, *before))
    if changed.rowcount == 0:
        raise HTTPException(409, "This order cannot have this status now")
