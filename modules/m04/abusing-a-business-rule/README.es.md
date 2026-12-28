# Abusar de una regla de negocio

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar una petición válida que rompe el negocio y proteger cada cambio de estado

## Prerrequisitos

[Un solo lugar para decidir](../one-place-to-decide/README.es.md).

## Conceptos

Carla abre el pedido 2 y ve 3500 centavos. Mientras lee, Ana cambia el precio a 9900. Carla presiona "Approve". El portal aprueba 9900. Todos habían iniciado sesión, cada persona usó una función de su propio rol, el pedido era el correcto y todos los campos eran válidos. Ninguna comprobación de este módulo ve un problema, y Nortefrio paga casi el triple de lo que aceptó.

Esto es el abuso de una regla de negocio. Una herramienta no lo encuentra, porque no sabe qué prometió el negocio. Lo encuentras preguntando, para cada acción:

- **¿En qué estado?** ¿Puede ocurrir demasiado pronto, demasiado tarde o hacia atrás?
- **¿Qué vio la persona?** ¿Sigue siendo verdad cuando llega la petición?
- **¿Cuántas veces?** ¿Y si la misma petición llega dos veces, o mil?
- **¿Cuánto?** ¿Qué significan aquí el cero, un número negativo o uno enorme?

Para la primera pregunta, escribe los estados de un pedido y los únicos caminos entre ellos:

| Estado nuevo | Viene de | Quién |
|---|---|---|
| `approved` | `open` | Los empleados, con el precio que vieron |
| `sent` | `approved` | El transportista |
| `delivered` | `approved` o `sent` | El transportista |

Nada vuelve atrás, y lo que no está en la tabla se rechaza. El último detalle es el tiempo. "Leer el estado y después cambiarlo" son dos pasos, y algo puede ocurrir entre ellos. Un solo comando hace los dos: `UPDATE ... WHERE status = 'open'` cambia la fila solo si el estado sigue siendo ese, y `rowcount` dice si cambió alguna.

## Ejemplos

Las dos historias como pruebas, en `tests/test_security.py`:

```python
def test_the_staff_approves_the_price_that_it_saw(log_in):
    ana, carla = log_in("ana"), log_in("carla")
    assert "Approve 3500 cents" in carla.get("/orders/2").text
    ana.post("/orders/2/price", data={"price": "9900"})
    assert carla.post("/orders/2/approval", data={"price": "3500"}).status_code == 409
    assert "9900 cents, open" in ana.get("/orders/2").text
    assert "9900 cents, approved" in carla.post("/orders/2/approval", data={"price": "9900"}).text


def test_a_delivery_never_goes_back(visitor, log_in):
    def notice(order, status):
        return visitor.post("/webhooks/deliveries", json={"order": order, "status": status}).status_code

    assert [notice(2, "sent"), notice(2, "delivered"), notice(999, "sent")] == [409] * 3
    assert [notice(1, "sent"), notice(1, "delivered"), notice(1, "sent")] == [200, 200, 409]
    assert log_in("carla").post("/orders/1/approval", data={"price": "12000"}).status_code == 409
    assert "12000 cents, delivered" in log_in("ana").get("/orders/1").text
```

El formulario de la aprobación ahora lleva el precio que ve Carla. En `app/templates/order.html`:

```html
<form method="post" action="/orders/{{ order.id }}/approval">
  <input type="hidden" name="price" value="{{ order.price }}"> <button>Approve {{ order.price }} cents</button>
</form>
```

En `app/orders.py`:

```python
@router.post("/orders/{order_id}/approval")
def approve(mine: MyOrders, order_id: OrderId, price: Annotated[int, Form(ge=1, le=10**9)]) -> Response:
    mine.approve(order_id, price)
    return go_to(f"/orders/{order_id}")
```

En `app/store.py`, importa `Any`, añade la tabla de los estados debajo de `SORTS` y reemplaza los métodos `change_price` y `approve`:

```python
from typing import Annotated, Any

# From which states an order may arrive at each one. A new order is open, and nothing goes back.
BEFORE = {"approved": ("open",), "sent": ("approved",), "delivered": ("approved", "sent")}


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
        changed = self.db.execute(f"UPDATE orders SET {new} WHERE {self.rule} AND id = :id AND {condition}",
                                  {"company": self.company, **values})
        if changed.rowcount == 0:
            raise HTTPException(409, refusal)
```

Y la función del transportista, al final del mismo archivo:

```python
def record_delivery(db: sqlite3.Connection, order_id: int, status: str) -> None:
    """For the carrier. An order that nobody approved cannot be on its way."""
    before = BEFORE[status]
    marks = ", ".join("?" * len(before))
    changed = db.execute(f"UPDATE orders SET status = ? WHERE id = ? AND status IN ({marks})",
                         (status, order_id, *before))
    if changed.rowcount == 0:
        raise HTTPException(409, "This order cannot have this status now")
```

Una prueba antigua debe cambiar con la regla. En `test_only_the_staff_approves`, la última línea envía el precio:

```python
    assert "3500 cents, approved" in carla.post("/orders/2/approval", data={"price": "3500"}).text
```

## Resultados esperados

Antes de la corrección, las dos pruebas fallan. La segunda muestra que el transportista puede entregar un pedido que nadie aprobó, e incluso uno que no existe:

```text
E       AssertionError: assert 200 == 409
E       assert [200, 200, 200] == [409, 409, 409]
```

Después de ella, todas las pruebas pasan. También es el momento de comprobar el módulo entero:

```bash
python ../application-security-study-guide/practice/check.py M04
```

```text
4 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

El verificador no conoce la historia de Carla. También aceptaba tu portal antes de esta lección.

## Errores comunes

Creer en el precio oculto: el portal nunca lo guarda. Solo lo compara con el precio de la tabla, así que un valor alterado termina en un rechazo. Olvidar `rowcount`: el comando no cambia nada, y la página dice que todo salió bien. Enumerar los pasos prohibidos, "no de `delivered` a `sent`": la lista nunca está completa. Comprobar solo en la página, ocultando el botón de un pedido aprobado: esta ya la conoces.

## Seguridad

En una tienda real, "probar" un descuento dos veces o pedir una cantidad negativa es fraude, aunque la página lo acepte. Infórmalo con el ejemplo más pequeño, en un entorno de pruebas y con permiso.

## Actividad guiada

1. Esta prueba pone una aprobación justo entre los dos pasos. Predice su resultado con el `change_price` de [Separar las empresas](../separating-companies/README.es.md) y con el nuevo. Después ejecútala con los dos.

```python
from fastapi import HTTPException

from app.store import Orders


def test_an_approval_between_the_look_and_the_change(portal, monkeypatch):
    first, second = connect(portal.state.folder), connect(portal.state.folder)
    ana = first.execute("SELECT * FROM people WHERE name = 'ana'").fetchone()
    find = Orders.find

    def slow_find(orders, order_id):
        order = find(orders, order_id)
        second.execute("UPDATE orders SET status = 'approved' WHERE id = 2")
        second.commit()
        return order

    monkeypatch.setattr(Orders, "find", slow_find)
    with pytest.raises(HTTPException):
        Orders(first, ana).change_price(2, 99000)
    first.close()
    second.close()
```

2. Para cada función nueva de Nortefrio, escribe una petición válida que rompe el negocio, la regla que faltaba y dónde comprobarla: (a) un cupón del 10% para el primer pedido de un proveedor, escrito en el formulario de un pedido; (b) un formulario que devuelve cajas, con los campos `order` y `quantity`; (c) reservas gratuitas del muelle de descarga, de una hora cada una.
3. Un proveedor quiere cancelar un pedido hasta que salga. Añade el estado `canceled` a la tabla de esta lección. ¿Qué línea cambia en `BEFORE`? ¿Un cambio de precio, una aprobación o una entrega de un pedido cancelado necesita código nuevo?

Compara con la [respuesta](../answers/README.es.md#abusar-de-una-regla-de-negocio).

## Resumen

Una petición válida todavía puede romper una promesa. Escribe los estados y los caminos entre ellos, envía con una aprobación lo que la persona vio, y comprueba y cambia en un solo comando. Para cada función pregunta: en qué estado, visto por quién, cuántas veces y cuánto.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Un solo lugar para decidir](../one-place-to-decide/README.es.md) · [Siguiente: Probar cada rol](../testing-every-role/README.es.md)
