# Campos que nadie debería enviar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Enumerar los campos que cada formulario puede cambiar y los que cada respuesta puede mostrar

## Prerrequisitos

[Funciones que solo oculta el menú](../functions-hidden-by-the-menu/README.es.md).

## Conceptos

Ana puede abrir su perfil y puede guardarlo. La función es correcta para ella, y el registro también. Pero el formulario tiene dos campos, teléfono y saludo, y el servidor acepta cuatro. Si añade `role=staff` a la petición, todo el trabajo de la última lección se pierde: el portal pregunta por el rol, y Ana acaba de escribirlo.

`company` vale tanto como `role`. Con otra empresa, Ana lee los pedidos de Bruno, y el nuevo `find_order` está de acuerdo con ella.

La causa es un atajo: "copia al registro lo que traiga el formulario". Es cómodo, y abre cada columna nueva de la tabla sin que nadie lo decida. El remedio es una lista de los campos que este formulario puede cambiar, escrita a mano.

El mismo atajo existe en la otra dirección. `SELECT *` seguido de `dict(row)` envía todas las columnas al otro lado. Hoy el feed muestra cinco campos inofensivos. El día en que alguien añada una nota interna a los pedidos, la nota sale en la próxima petición. Así que una respuesta también necesita su lista. El costo es una línea más que cambiar por cada campo nuevo, y esa línea es el momento de la decisión.

## Ejemplos

En `tests/test_requirements.py`, borra la segunda marca, `T5, waits for M04`, y la línea `import pytest`, que ya nadie usa. Después añade las dos direcciones a `tests/test_security.py`, con el import al principio:

```python
from app.database import connect


def test_the_profile_changes_two_fields(log_in):
    ana = log_in("ana")
    form = {"phone": "555-0199", "greeting": "Hi", "company": "Vale Verde", "name": "bruno", "id": "1"}
    page = ana.post("/profile", data=form).text
    assert "ana, Serra Azul, supplier" in page and "555-0199" in page
    assert "Wooden pallets" not in ana.get("/orders").text


def test_a_new_column_does_not_leave_by_the_feed(portal, visitor):
    db = connect(portal.state.folder)
    db.execute("ALTER TABLE orders ADD COLUMN staff_note TEXT DEFAULT 'pays late'")
    db.close()
    first = visitor.get("/feed/orders", headers={"X-Feed-Key": "practice-feed-key"}).json()[0]
    assert set(first) == {"id", "company", "item", "price", "status"}
```

En `app/people.py`, los parámetros de la función se convierten en la lista. Cambia los imports, borra la línea de `LONGEST_GREETING` y reemplaza `change_profile`:

```python
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request


@router.post("/profile")
def change_profile(db: Database, person: Person, phone: Annotated[str, Form()],
                   greeting: Annotated[str, Form(max_length=200)]) -> Response:
    """These are the two fields that a person may change. Any other one in the form is ignored."""
    if not PHONE.fullmatch(phone):
        raise HTTPException(422, "The phone has digits, spaces and hyphens, such as 555-0100")
    db.execute("UPDATE people SET phone = ?, greeting = ? WHERE id = ?", (phone, greeting, person["id"]))
    return go_to("/profile")
```

En `app/partners.py`, reemplaza la última línea de `feed`:

```python
    return [dict(row) for row in db.execute("SELECT id, company, item, price, status FROM orders ORDER BY id")]
```

Ejecuta las pruebas y pregunta al verificador por `role-changed-by-the-profile`.

## Resultados esperados

Antes de la corrección, tres pruebas fallan. La del feed muestra lo que saldría:

```text
E         Extra items in the left set:
E         'staff_note'
```

Después de ella, esas tres pasan, y el verificador no encuentra problemas. Pero una prueba más antigua ahora falla:

```text
FAILED tests/test_security.py::test_the_greeting_does_not_run - assert '{{ 11...
```

El formulario tiene dos campos, y ahora los dos son obligatorios, como en la página. Esa prueba envía solo uno. La primera actividad la repara y busca otras que no se pusieron en rojo.

## Errores comunes

Quitar solo `role` de la lista: `company` sigue ahí, y el verificador dice `the attack still works`. Una lista de campos prohibidos, "todo menos el rol": la próxima columna queda abierta otra vez. Ocultar el campo, o ponerlo `readonly` en la página: la página es una sugerencia. Entregar la fila entera a una respuesta y confiar en que la pantalla muestre menos: quien lee la respuesta lo ve todo.

## Seguridad

La demostración cambia solo a Ana, en una carpeta temporal de la prueba. En un sistema real, no "pruebes" a convertirte en administrador para ver si funciona: tendrías poder sobre los datos de otras personas, y un registro de haberlo tomado.

## Actividad guiada

1. En tus pruebas, busca `post("/profile"`. Repara la prueba que falló. Después encuentra las pruebas que todavía pasan, pero reciben 422 por una razón nueva, un campo que falta, y ya no demuestran lo que dice su nombre. ¿Cómo puedes demostrar que se volvieron inútiles?
2. El portal ignora un campo desconocido. FastAPI también puede [rechazar el formulario](https://fastapi.tiangolo.com/tutorial/request-form-models/) que tiene uno. Da una ventaja y un costo de rechazar. ¿Qué elegirías para este formulario, y para un programa que envía pedidos?
3. Haz una tabla con las columnas `name`, `company`, `role`, `phone`, `password` y `second_factor` de `people`. Para cada una, di quién puede cambiarla, por qué camino, y en qué páginas puede aparecer.

Compara con la [respuesta](../answers/README.es.md#campos-que-nadie-debería-enviar).

## Resumen

Escribe la lista de campos que un formulario puede cambiar y la lista que una respuesta puede mostrar. No copies un formulario a un registro, ni un registro a una respuesta. Cuando un formulario cambia, lee de nuevo las pruebas antiguas: un rechazo por la razón equivocada también se ve verde.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Funciones que solo oculta el menú](../functions-hidden-by-the-menu/README.es.md) · [Siguiente: Separar las empresas](../separating-companies/README.es.md)
