# Pedidos solo para su dueño: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

`app/repairs.py` cambia casi por completo, porque las rutas dejan de hablar con la base de datos. El archivo nuevo tiene la regla.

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

## Verificación

Lo ejecutamos en Linux, como Ines, contra las reparaciones de Tomas. Antes:

```text
GET /repairs/2                                 200 {"id":2,"customer":"tomas","bicycle":"Red racing bicycle", ...}
GET /repairs?customer=tomas                    200 [the 2 repairs of tomas]
PATCH /repairs/2 {"note":"practice"}           404 {"detail":"No such repair"}
POST /repairs/2/cancel {"customer":"ines"}     200 {"id":2, ... "status":"cancelled","note":"practice", ...}
POST /pickups {"repairs":[3,4], ...}           200 {"repairs":[3,4]}
```

Mira la tercera línea. La respuesta está bien y la nota se guardó: la línea siguiente la muestra. Después de la corrección:

```text
GET /repairs/2                                 404 {"detail":"No such repair"}
GET /repairs?customer=tomas                    200 []
PATCH /repairs/2 {"note":"practice"}           404 {"detail":"No such repair"}
POST /repairs/2/cancel {"customer":"ines"}     404 {"detail":"No such repair"}
POST /pickups {"repairs":[3,4], ...}           404 {"detail":"No such repair"}
```

Tomas encuentra la reparación 2 todavía en espera y sin nota. El verificador pasa de 8 problemas a ninguno:

```text
m09/orders-only-for-their-owner: 0 problem(s).
```

## Decisiones

**La regla está en el SQL, y no en un `if`.** Cada comando tiene `REACH`. Una comparación después de la lectura también funciona, pero necesita que alguien la recuerde. Aquí la ruta recibe `Repairs`, que ya sabe quién pregunta, y no existe una función que encuentre una reparación sin una persona.

**El filtro no es la regla.** La lista antigua usaba `customer` para dos cosas: lo que la página quiere mostrar y lo que la persona puede ver. Cuando una variable tiene los dos sentidos, el visitante escribe el permiso. Ahora el filtro viene después de la regla, con `AND`, y solo puede acortar la lista.

**Primero el dueño, después el estado.** Si el servicio respondiera 409 para una reparación de Tomas que ya está lista, Ines conocería su estado, un número a la vez. El orden de las dos preguntas es parte de la regla.

**Una transacción para la entrega.** El bucle puede guardar en cualquier orden, porque nada cuenta antes del último `commit`. Rechazado: comprobar toda la lista primero y guardar en un segundo bucle. También funciona, y es más largo.

## Lo que quedó fuera

Los tokens fijos no son un login, y uno de verdad tiene el trabajo de M03. Los rechazos no dejan rastro, aunque alguien que pide diez reparaciones de otras personas merece una alerta. Dos peticiones en el mismo momento pueden ver, las dos, una reparación en espera: una cancelación ganaría al cambio a `ready` del taller. La salida es poner el estado en el `WHERE` del comando.

## Extensiones

1. Solo en `app/store.py`, si la regla está en un solo lugar. La persona tiene una `house` y la reparación también, y `REACH` pasa a ser `((:shop AND house = :house) OR customer = :person)`. Ninguna ruta cambia. Si tuviste que abrir más de un archivo con rutas, la regla todavía no está en un solo lugar.
2. La aplicación conoce sus propias rutas: `app.openapi()["paths"]` tiene cada camino y método. Una prueba las recorre y exige que cada una esté en una tabla con lo que recibe un extraño. Una ruta nueva que no está en la tabla hace fallar la prueba, y su autor tiene que responder la pregunta. No demuestra que la respuesta esté bien, solo que alguien pensó en ella. La idea es la de [Probar cada rol](../../../modules/m04/testing-every-role/README.es.md).

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)
