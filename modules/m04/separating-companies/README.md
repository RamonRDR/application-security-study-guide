# Separating Companies

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Put the company in every query so that forgetting it is hard

## Prerequisites

[Fields Nobody Should Send](../fields-nobody-should-send/README.md).

## Concepts

Your portal is right today. Every query about orders has the rule of the company, or passes through `find_order` first. How many people need to remember this? All of them, in every new function, forever. One forgotten `WHERE` shows the orders of one supplier to another, and the page looks normal.

When several customers share one system and one database, each customer is often called a tenant. The defense is to change the question. Instead of "did I remember the company?", make it hard to ask without it:

1. **One file has the queries.** Only `app/store.py` names the table of orders.
2. **An object that knows who asks.** To read an order, a function receives `Orders`, which was created with the person of the session. There is no way to create it without a person.
3. **A test that watches the border.** It fails when another file names the table.

Some work has no company: the accounting system reads everything, and the carrier changes any order. These two get their own functions, with names that say it. An exception with a name is easy to find in a review.

The cost is one more layer, and queries far from the pages that use them. Some databases can also apply the rule by themselves: PostgreSQL has [row security policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html). SQLite does not have them, and there the owner of the table normally passes over the rule, so they also need care.

## Examples

First the test of the border, in `tests/test_security.py`, with the two imports at the top:

```python
import re
from pathlib import Path


def test_only_two_files_name_the_table_of_orders():
    names = {path.name for path in Path("app").glob("*.py")
             if re.search(r"(FROM|JOIN|INTO|UPDATE) orders\b", path.read_text(encoding="utf-8"))}
    assert names == {"store.py", "database.py"}
```

`database.py` creates the practice data, so it stays. Create `app/store.py`:

```python
"""The only file that reads and changes orders for a person. The company is part of each query."""
import re
import sqlite3
from typing import Annotated

from fastapi import Depends, HTTPException

from app.access import Database, Person

# The name of a column cannot be a parameter, so the visitor chooses a key and the code has the SQL.
SORTS = {"number": "id", "item": "item, id", "price": "price, id"}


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
        order = self.db.execute(f"SELECT * FROM orders WHERE {self.rule} AND id = :id",
                                {"company": self.company, "id": order_id}).fetchone()
        if order is None:
            raise HTTPException(404, "No such order")
        return order

    def search(self, text: str, sort: str) -> list[sqlite3.Row]:
        query = f"SELECT * FROM orders WHERE {self.rule} AND item LIKE :text ESCAPE '\\' ORDER BY {SORTS[sort]}"
        return self.db.execute(query, {"company": self.company, "text": f"%{as_text(text)}%"}).fetchall()

    def change_price(self, order_id: int, price: int) -> None:
        if self.find(order_id)["status"] != "open":
            raise HTTPException(409, "The price was already approved")
        self.db.execute(f"UPDATE orders SET price = :price WHERE {self.rule} AND id = :id",
                        {"company": self.company, "id": order_id, "price": price})

    def approve(self, order_id: int) -> None:
        self.find(order_id)
        self.db.execute(f"UPDATE orders SET status = 'approved' WHERE {self.rule} AND id = :id",
                        {"company": self.company, "id": order_id})


MyOrders = Annotated[Orders, Depends(Orders)]


def every_order(db: sqlite3.Connection) -> list[sqlite3.Row]:
    """For the accounting system, which has no company. The columns are listed, so a new one does not leave."""
    return db.execute("SELECT id, company, item, price, status FROM orders ORDER BY id").fetchall()


def record_delivery(db: sqlite3.Connection, order_id: int, status: str) -> None:
    """For the carrier, which has no company either."""
    db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
```

`Depends(Orders)` tells FastAPI to create the object for each request, with the connection and the person. The piece of SQL in `self.rule` is one of two texts of the code, and the company travels as a parameter.

In `app/orders.py`, delete `SORTS`, `as_text` and `find_order`, with the `import sqlite3`. Import the new names and replace three functions:

```python
from app.store import SORTS, MyOrders


@router.get("/orders", response_class=HTMLResponse)
def orders(request: Request, mine: MyOrders, person: Person,
           search: Annotated[str, Query(max_length=100)] = "",
           sort: Literal["number", "item", "price"] = "number") -> Response:
    return pages.TemplateResponse(request, "orders.html", {
        "person": person, "orders": mine.search(search, sort), "search": search, "sort": sort, "sorts": SORTS})


@router.post("/orders/{order_id}/price")
def change_price(mine: MyOrders, person: Person, order_id: OrderId, price: Annotated[int, Form(ge=1, le=10**9)]) -> Response:
    if person["role"] != "supplier":
        raise HTTPException(403, "Only the supplier changes the price")
    mine.change_price(order_id, price)
    return go_to(f"/orders/{order_id}")


@router.post("/orders/{order_id}/approval")
def approve(mine: MyOrders, person: Person, order_id: OrderId) -> Response:
    if person["role"] != "staff":
        raise HTTPException(403, "Only the staff approves")
    mine.approve(order_id)
    return go_to(f"/orders/{order_id}")
```

In the other four, `order_page`, `comment`, `add_document` and `read_document`, make two small changes. Add the parameter `mine: MyOrders` after the first one, and write `mine.find(order_id)` in the place of `find_order(db, order_id, person)`:

```python
@router.post("/orders/{order_id}/comments")
def comment(db: Database, mine: MyOrders, person: Person, order_id: OrderId, text: Annotated[str, Form(max_length=1000)]) -> Response:
    mine.find(order_id)
```

Do the same in `tracking`, in `app/partners.py`. There, the import of `find_order` goes away, and the two systems use their own functions:

```python
from app.orders import OrderId
from app.store import MyOrders, every_order, record_delivery

# The last line of feed:
    return [dict(row) for row in every_order(db)]

# In delivery, in the place of db.execute:
    record_delivery(db, notice.order, notice.status)
```

Run the tests and ask the checker about `order-of-another-company`.

## Expected results

Before the change, the test of the border names the files that write their own queries (shortened):

```text
E         Extra items in the left set:
E         'partners.py'
E         'orders.py'
```

After it, all the tests pass, and no older test changed. This is the best sign that you moved the code and kept its behavior.

## Common errors

Writing the rule backwards, `if person["role"] == "supplier"` for the company and everything for the rest: a new role starts by seeing it all. Giving `Orders` a parameter such as `company=None` for the special cases: one day someone forgets it, and `None` means everyone. Filtering in Python after reading all the rows: the page is right, and the total, the pages of a list and the next function are not.

## Safety

Data of one customer shown to another is an incident, even when nobody attacked. If you find it in a real system, keep the evidence small, do not open more records to "measure" it, and tell the owner.

## Guided activity

1. Nortefrio wants to show how many comments there are in the orders that a person may see. The table `comments` has no company. Write the method `count_comments` of `Orders`, and a test with the three people, after Bruno comments his order 3.
2. Which of these lines, written in `app/people.py`, does the test of the border notice? Decide before you try. What follows from the result?

```python
db.execute("DELETE FROM orders")
db.execute("select * from orders")
db.execute(f"SELECT * FROM {table}")
db.execute("SELECT * FROM comments, orders")
```

3. Nortefrio hires an auditor, who must read the orders of two companies, Serra Azul and Vale Verde, and no other. The role `auditor` does not exist yet. With the code of today, what would a person with this role and the company `Nortefrio` see? Describe the change that you would make, and where.

Compare with the [answer](../answers/README.md#separating-companies).

## Summary

Put the queries of a shared table in one place, and give the functions an object that already knows who asks. Let the smallest view be the default, give names to the exceptions, and keep a test at the border.

## Navigation

[Guide](../../../README.md) · [Previous: Fields Nobody Should Send](../fields-nobody-should-send/README.md) · [Next: One Place to Decide](../one-place-to-decide/README.md)
