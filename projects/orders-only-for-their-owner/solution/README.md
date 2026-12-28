# Orders Only for Their Owner: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

`app/repairs.py` changes almost completely, because the routes stop talking to the database. The new file has the rule.

[`app/repairs.py`](../../../practice/m09/orders-only-for-their-owner/answer/app/repairs.py)

```diff
@@ -1,6 +1,5 @@
-"""The routes of the repairs. This file has defects on purpose."""
+"""The routes of the repairs. They ask app/store.py for a repair and never ask the database."""
 import csv
 import io
-import sqlite3
 from datetime import date
 from typing import Literal
@@ -9,17 +8,14 @@
 from pydantic import BaseModel, Field
 
-from app.database import Database
 from app.people import Asking
+from app.store import Reachable
 
 router = APIRouter()
 Repair = dict[str, str | int | None]
+COLUMNS = ["id", "customer", "bicycle", "price", "status"]
 
 
 class Note(BaseModel):
     note: str = Field(max_length=200)
-
-
-class Cancellation(BaseModel):
-    customer: str
 
 
@@ -33,74 +29,56 @@
 
 
-def find(db: sqlite3.Connection, repair_id: int) -> sqlite3.Row:
-    repair: sqlite3.Row | None = db.execute("SELECT * FROM repairs WHERE id = ?", (repair_id,)).fetchone()
-    if repair is None:
-        raise HTTPException(404, "No such repair")
-    return repair
-
-
 @router.get("/repairs")
-def every(db: Database, person: Asking, status: str | None = None, customer: str | None = None) -> list[Repair]:
-    if customer is None and person.role != "shop":
-        customer = person.name
-    query = "SELECT * FROM repairs WHERE (:status IS NULL OR status = :status) AND (:customer IS NULL OR customer = :customer)"
-    return [dict(row) for row in db.execute(query + " ORDER BY id", {"status": status, "customer": customer})]
+def every(repairs: Reachable, status: str | None = None, customer: str | None = None) -> list[Repair]:
+    return [dict(row) for row in repairs.search(status, customer)]
 
 
 @router.get("/repairs.csv")
-def file(db: Database, person: Asking) -> Response:
+def file(repairs: Reachable) -> Response:
     text = io.StringIO()
     lines = csv.writer(text)
-    lines.writerow(["id", "customer", "bicycle", "price", "status"])
-    lines.writerows(tuple(row) for row in db.execute("SELECT id, customer, bicycle, price, status FROM repairs ORDER BY id"))
+    lines.writerow(COLUMNS)
+    lines.writerows([row[column] for column in COLUMNS] for row in repairs.search())
     return Response(text.getvalue(), media_type="text/csv")
 
 
 @router.get("/repairs/{repair_id}")
-def one(db: Database, person: Asking, repair_id: int) -> Repair:
-    return dict(find(db, repair_id))
+def one(repairs: Reachable, repair_id: int) -> Repair:
+    return dict(repairs.find(repair_id))
 
 
 @router.patch("/repairs/{repair_id}")
-def write_note(db: Database, person: Asking, repair_id: int, body: Note) -> Repair:
-    db.execute("UPDATE repairs SET note = ? WHERE id = ?", (body.note, repair_id))
-    db.commit()
-    repair = find(db, repair_id)
-    if person.role != "shop" and repair["customer"] != person.name:
-        raise HTTPException(404, "No such repair")
-    return dict(repair)
+def write_note(repairs: Reachable, repair_id: int, body: Note) -> Repair:
+    repairs.write_note(repair_id, body.note)
+    repairs.db.commit()
+    return dict(repairs.find(repair_id))
 
 
 @router.post("/repairs/{repair_id}/cancel")
-def cancel(db: Database, person: Asking, repair_id: int, body: Cancellation) -> Repair:
-    if person.role != "shop" and body.customer != person.name:
-        raise HTTPException(403, "This repair is not yours")
-    if find(db, repair_id)["status"] != "waiting":
+def cancel(repairs: Reachable, repair_id: int) -> Repair:
+    # The page of the shop still sends the name of the customer. Nothing here reads it.
+    if repairs.find(repair_id)["status"] != "waiting":
         raise HTTPException(409, "Only a repair that waits can be cancelled")
-    db.execute("UPDATE repairs SET status = 'cancelled' WHERE id = ?", (repair_id,))
-    db.commit()
-    return dict(find(db, repair_id))
+    repairs.set_status(repair_id, "cancelled")
+    repairs.db.commit()
+    return dict(repairs.find(repair_id))
 
 
 @router.post("/pickups")
-def pick_up(db: Database, person: Asking, body: Pickup) -> dict[str, list[int]]:
-    """One visit to the shop may take several bicycles."""
-    first = find(db, body.repairs[0])
-    if person.role != "shop" and first["customer"] != person.name:
-        raise HTTPException(404, "No such repair")
+def pick_up(repairs: Reachable, body: Pickup) -> dict[str, list[int]]:
+    """One visit to the shop may take several bicycles. Either all of them are booked or none is."""
     for repair_id in body.repairs:
-        if find(db, repair_id)["status"] != "ready":
+        if repairs.find(repair_id)["status"] != "ready":
             raise HTTPException(409, "Repair %d is not ready" % repair_id)
-        db.execute("UPDATE repairs SET pickup = ? WHERE id = ?", (body.day.isoformat(), repair_id))
-    db.commit()
+        repairs.set_pickup(repair_id, body.day.isoformat())
+    repairs.db.commit()
     return {"repairs": body.repairs}
 
 
 @router.post("/repairs/{repair_id}/status")
-def change_status(db: Database, person: Asking, repair_id: int, body: Status) -> Repair:
+def change_status(repairs: Reachable, person: Asking, repair_id: int, body: Status) -> Repair:
     if person.role != "shop":
         raise HTTPException(403, "Only the shop changes the status")
-    find(db, repair_id)
-    db.execute("UPDATE repairs SET status = ? WHERE id = ?", (body.status, repair_id))
-    db.commit()
-    return dict(find(db, repair_id))
+    repairs.set_status(repair_id, body.status)
+    repairs.db.commit()
+    return dict(repairs.find(repair_id))
```

[`app/store.py`](../../../practice/m09/orders-only-for-their-owner/answer/app/store.py)

```python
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
```

## Verification

We ran it on Linux, as Ines, against the repairs of Tomas. Before:

```text
GET /repairs/2                                 200 {"id":2,"customer":"tomas","bicycle":"Red racing bicycle", ...}
GET /repairs?customer=tomas                    200 [the 2 repairs of tomas]
PATCH /repairs/2 {"note":"practice"}           404 {"detail":"No such repair"}
POST /repairs/2/cancel {"customer":"ines"}     200 {"id":2, ... "status":"cancelled","note":"practice", ...}
POST /pickups {"repairs":[3,4], ...}           200 {"repairs":[3,4]}
```

Look at the third line. The answer is right and the note was saved: the next line shows it. After the correction:

```text
GET /repairs/2                                 404 {"detail":"No such repair"}
GET /repairs?customer=tomas                    200 []
PATCH /repairs/2 {"note":"practice"}           404 {"detail":"No such repair"}
POST /repairs/2/cancel {"customer":"ines"}     404 {"detail":"No such repair"}
POST /pickups {"repairs":[3,4], ...}           404 {"detail":"No such repair"}
```

Tomas finds repair 2 still waiting and without a note. The checker goes from 8 problems to none:

```text
m09/orders-only-for-their-owner: 0 problem(s).
```

## Decisions

**The rule is in the SQL, and not in an `if`.** Each command has `REACH`. A comparison after the reading also works, but it needs someone to remember it. Here a route receives `Repairs`, which already knows who asks, and there is no function that finds a repair without a person.

**The filter is not the rule.** The old list used `customer` for two things: what the page wants to show and what the person may see. When one variable has both meanings, the visitor writes the permission. Now the filter comes after the rule, with `AND`, and can only make the list shorter.

**First the owner, then the status.** If the service answered 409 for a repair of Tomas that is already ready, Ines would learn its status one number at a time. The order of the two questions is part of the rule.

**One transaction for the pickup.** The loop may save in any order, because nothing counts before the last `commit`. Rejected: checking the whole list first and saving in a second loop. It works too, and is longer.

## What was left out

Fixed tokens are not a login, and a real one has the work of M03. The refusals leave no trace, although someone who asks for ten repairs of other people deserves an alert. Two requests at the same moment may both see a repair that waits: a cancellation would then win over the change to `ready` of the shop. The way out is to put the status in the `WHERE` of the command.

## Extensions

1. Only in `app/store.py`, if the rule is in one place. The person has a `house` and the repair too, and `REACH` becomes `((:shop AND house = :house) OR customer = :person)`. No route changes. If you had to open more than one file with routes, the rule is not in one place yet.
2. The application knows its own routes: `app.openapi()["paths"]` has every path and method. A test goes through them and requires each one to be in a table with what a stranger receives. A new route that is not in the table makes the test fail, and its author has to answer the question. It does not prove that the answer is right, only that somebody thought about it. The idea is the one of [Testing Every Role](../../../modules/m04/testing-every-role/README.md).

---

[Guide](../../../README.md) · [Back to the project](../README.md)
