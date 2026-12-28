# Separar las empresas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Incluir la empresa en cada consulta, de modo que sea difícil olvidarla

## Prerrequisitos

[Campos que nadie debería enviar](../fields-nobody-should-send/README.es.md).

## Conceptos

Tu portal está bien hoy. Toda consulta sobre pedidos tiene la regla de la empresa, o pasa antes por `find_order`. ¿Cuántas personas deben recordarlo? Todas, en cada función nueva, para siempre. Un `WHERE` olvidado muestra los pedidos de un proveedor a otro, y la página parece normal.

Cuando varios clientes comparten un sistema y una base de datos, cada cliente suele llamarse tenant (inquilino). La defensa es cambiar la pregunta. En lugar de "¿me acordé de la empresa?", haz que sea difícil consultar sin ella:

1. **Un archivo tiene las consultas.** Solo `app/store.py` nombra la tabla de pedidos.
2. **Un objeto que sabe quién pregunta.** Para leer un pedido, una función recibe `Orders`, creado con la persona de la sesión. No hay forma de crearlo sin una persona.
3. **Una prueba que vigila la frontera.** Falla cuando otro archivo nombra la tabla.

Algunos trabajos no tienen empresa: el sistema de contabilidad lo lee todo, y el transportista cambia cualquier pedido. Estos dos tienen sus propias funciones, con nombres que lo dicen. Una excepción con nombre es fácil de encontrar en una revisión.

El costo es una capa más, y consultas lejos de las páginas que las usan. Algunas bases de datos también aplican la regla por sí mismas: PostgreSQL tiene [políticas de seguridad por fila](https://www.postgresql.org/docs/current/ddl-rowsecurity.html). SQLite no las tiene, y allí el dueño de la tabla normalmente pasa por encima de la regla, así que también necesitan cuidado.

## Ejemplos

Primero la prueba de la frontera, en `tests/test_security.py`, con los dos imports al principio:

```python
import re
from pathlib import Path


def test_only_two_files_name_the_table_of_orders():
    names = {path.name for path in Path("app").glob("*.py")
             if re.search(r"(FROM|JOIN|INTO|UPDATE) orders\b", path.read_text(encoding="utf-8"))}
    assert names == {"store.py", "database.py"}
```

`database.py` crea los datos de la práctica, así que se queda. Crea `app/store.py`:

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

`Depends(Orders)` le dice a FastAPI que cree el objeto en cada petición, con la conexión y la persona. El trozo de SQL en `self.rule` es uno de dos textos del código, y la empresa viaja como parámetro.

En `app/orders.py`, borra `SORTS`, `as_text` y `find_order`, con el `import sqlite3`. Importa los nombres nuevos y reemplaza tres funciones:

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

En las otras cuatro, `order_page`, `comment`, `add_document` y `read_document`, haz dos cambios pequeños. Añade el parámetro `mine: MyOrders` después del primero y escribe `mine.find(order_id)` en el lugar de `find_order(db, order_id, person)`:

```python
@router.post("/orders/{order_id}/comments")
def comment(db: Database, mine: MyOrders, person: Person, order_id: OrderId, text: Annotated[str, Form(max_length=1000)]) -> Response:
    mine.find(order_id)
```

Haz lo mismo en `tracking`, en `app/partners.py`. Ahí, el import de `find_order` desaparece, y los dos sistemas usan sus propias funciones:

```python
from app.orders import OrderId
from app.store import MyOrders, every_order, record_delivery

# The last line of feed:
    return [dict(row) for row in every_order(db)]

# In delivery, in the place of db.execute:
    record_delivery(db, notice.order, notice.status)
```

Ejecuta las pruebas y pregunta al verificador por `order-of-another-company`.

## Resultados esperados

Antes del cambio, la prueba de la frontera nombra los archivos que escriben sus propias consultas (salida acortada):

```text
E         Extra items in the left set:
E         'partners.py'
E         'orders.py'
```

Después de él, todas las pruebas pasan, y ninguna prueba antigua cambió. Es la mejor señal de que moviste el código y conservaste su comportamiento.

## Errores comunes

Escribir la regla al revés, `if person["role"] == "supplier"` para la empresa y todo para el resto: un rol nuevo empieza viéndolo todo. Darle a `Orders` un parámetro como `company=None` para los casos especiales: un día alguien lo olvida, y `None` significa todos. Filtrar en Python después de leer todas las filas: la página queda bien, y el total, las páginas de una lista y la próxima función, no.

## Seguridad

Los datos de un cliente mostrados a otro son un incidente, aunque nadie haya atacado. Si lo encuentras en un sistema real, guarda poca evidencia, no abras más registros para "medir" el problema y avisa al dueño.

## Actividad guiada

1. Nortefrio quiere mostrar cuántos comentarios hay en los pedidos que una persona puede ver. La tabla `comments` no tiene empresa. Escribe el método `count_comments` de `Orders`, y una prueba con las tres personas, después de que Bruno comente su pedido 3.
2. ¿Cuáles de estas líneas, escritas en `app/people.py`, detecta la prueba de la frontera? Decide antes de probar. ¿Qué concluyes del resultado?

```python
db.execute("DELETE FROM orders")
db.execute("select * from orders")
db.execute(f"SELECT * FROM {table}")
db.execute("SELECT * FROM comments, orders")
```

3. Nortefrio contrata una auditoría, y la persona responsable debe leer los pedidos de dos empresas, Serra Azul y Vale Verde, y de ninguna otra. El rol `auditor` todavía no existe. Con el código de hoy, ¿qué vería una persona con ese rol y la empresa `Nortefrio`? Describe el cambio que harías, y dónde.

Compara con la [respuesta](../answers/README.es.md#separar-las-empresas).

## Resumen

Pon las consultas de una tabla compartida en un solo lugar y dales a las funciones un objeto que ya sabe quién pregunta. Deja la vista más pequeña por defecto, ponles nombre a las excepciones y mantén una prueba en la frontera.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Campos que nadie debería enviar](../fields-nobody-should-send/README.es.md) · [Siguiente: Un solo lugar para decidir](../one-place-to-decide/README.es.md)
