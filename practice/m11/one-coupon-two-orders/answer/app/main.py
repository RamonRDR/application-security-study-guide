"""The orders of a tea shop, with coupons."""
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.shipping import ShippingDown, ask_the_carrier

# All the prices are in cents.
PRICE = 2400
DISCOUNT = 1000
COUPONS = ("WELCOME", "THANKS")


class NewOrder(BaseModel):
    person: str = Field(min_length=1, max_length=40)
    city: str = Field(max_length=40)
    coupon: str | None = None


@contextmanager
def database(folder: Path) -> Iterator[sqlite3.Connection]:
    """One transaction: everything is saved at the end, or nothing when there is an error."""
    connection = sqlite3.connect(folder / "shop.db", timeout=5)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def create_app(folder: Path = Path("data"), shipping: Callable[[str], int] = ask_the_carrier) -> FastAPI:
    app = FastAPI()
    folder.mkdir(exist_ok=True)
    with database(folder) as db:
        db.execute("CREATE TABLE IF NOT EXISTS coupons (code TEXT PRIMARY KEY, used INTEGER NOT NULL DEFAULT 0)")
        db.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, person TEXT, coupon TEXT, total INTEGER)")
        db.executemany("INSERT OR IGNORE INTO coupons (code) VALUES (?)", [(code,) for code in COUPONS])

    @app.post("/orders", status_code=201)
    def order(new: NewOrder) -> dict[str, int]:
        if new.coupon is not None:
            with database(folder) as db:
                coupon = db.execute("SELECT used FROM coupons WHERE code = ?", (new.coupon,)).fetchone()
            if coupon is None or coupon["used"]:
                raise HTTPException(409, "This coupon is not valid")
        try:
            delivery = shipping(new.city)
        except ShippingDown:
            raise HTTPException(503, "No price for the delivery now. Try again later") from None
        total = PRICE + delivery - (DISCOUNT if new.coupon is not None else 0)
        with database(folder) as db:
            if new.coupon is not None:
                # The check above is only a quick answer. This line decides, because the database does it in one step.
                taken = db.execute("UPDATE coupons SET used = 1 WHERE code = ? AND used = 0", (new.coupon,))
                if taken.rowcount != 1:
                    raise HTTPException(409, "This coupon is not valid")
            number = db.execute("INSERT INTO orders (person, coupon, total) VALUES (?, ?, ?)",
                                (new.person, new.coupon, total)).lastrowid
        return {"id": number or 0, "total": total}

    @app.get("/orders")
    def orders() -> list[dict[str, str | int | None]]:
        with database(folder) as db:
            return [dict(row) for row in db.execute("SELECT id, person, coupon, total FROM orders ORDER BY id")]

    return app
