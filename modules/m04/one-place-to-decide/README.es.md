# Un solo lugar para decidir

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Llevar las comprobaciones de permiso dispersas a una política que rechaza por defecto

## Prerrequisitos

[Separar las empresas](../separating-companies/README.es.md). Opcional: [scopes y roles](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/scopes-and-roles/README.es.md) en la guía de FastAPI.

## Conceptos

"¿Quién puede hacer qué en este portal?" Hoy nadie puede responder sin leer todas las funciones. Tres de ellas tienen un `if` sobre el rol, muchas solo piden iniciar sesión al recibir `Person`, y algunas no piden nada. ¿`/health` está abierto a propósito, o alguien lo olvidó? El código no lo dice.

El problema es el valor por defecto. Una función nueva sin ninguna comprobación queda abierta, así que olvidar es abrir. Una política lo invierte: una tabla tiene una regla para cada dirección, una función la lee antes que todo, y una dirección que no está en la tabla se rechaza. Ahora olvidar es cerrar, y quien olvidó lo nota en el primer intento. OWASP pone esta regla, denegar por defecto, en sus [consejos sobre control de acceso](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/).

La tabla responde a una sola pregunta: ¿este tipo de persona puede usar esta dirección? Tres preguntas, tres lugares:

| Pregunta | Lugar |
|---|---|
| ¿Este rol puede usar esta dirección? | `app/policy.py` |
| ¿Qué pedidos alcanza esta persona? | `Orders`, en `app/store.py` |
| ¿Qué campos puede cambiar el formulario? | Los parámetros de cada función |

El costo: cada dirección nueva necesita una línea en otro archivo, y un error en una función ahora afecta a todas las páginas. Por eso este archivo es pequeño y tiene muchas pruebas.

## Ejemplos

La demostración crea una función que alguien olvidó proteger. En `tests/test_security.py`:

```python
def test_an_address_without_a_rule_is_refused(portal, visitor, log_in):
    @portal.get("/new")
    def new():
        return "forgotten"

    assert visitor.get("/new").status_code == 401
    assert log_in("carla").get("/new").status_code == 403


def test_the_description_of_the_portal_is_off(visitor):
    assert [visitor.get(path).status_code for path in ("/docs", "/redoc", "/openapi.json")] == [404] * 3
```

La tabla tiene 28 reglas, así que copia el archivo y después léelo:

```bash
cp ../application-security-study-guide/stockgate/0.4/app/policy.py app/
```

Estas son tres de sus reglas y la función completa que decide:

```python
    "GET /health": ANYONE,
    "GET /staff/people": STAFF,
    "GET /feed/orders": PARTNER,


def check_access(request: Request, db: Database) -> None:
    """Run before every function of the portal, because main.py gives it to the whole application."""
    rule = RULES.get(f"{request.method} {request.scope['route'].path}")
    if rule in (ANYONE, PARTNER):
        return
    person = sessions.find_person(db, request)
    if person is None:
        raise HTTPException(401, "Log in first")
    if rule is None or person["role"] not in rule:
        raise HTTPException(403, "You may not do this")
    request.state.person = person
```

`PARTNER` es solo un aviso para quien lee: esa función demuestra por sí misma quién llama. Ahora conéctala. La política necesita `Database`, y `app/access.py` dependerá de la política, así que mueve esa línea de `app/access.py` al final de `app/database.py`, con sus imports:

```python
from typing import Annotated
from fastapi import Depends, Request

Database = Annotated[sqlite3.Connection, Depends(database, scope="function")]
```

En `app/access.py`, impórtala y reemplaza `current_person`. Los otros archivos pueden seguir importando `Database` desde aquí:

```python
from app.database import Database, hash_password


def current_person(request: Request) -> sqlite3.Row:
    """The person that policy.py already accepted for this address."""
    return request.state.person
```

En `app/main.py`, dale la función a la [aplicación entera](https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/) y desactiva las páginas que la describen:

```python
from fastapi import Depends, FastAPI, Request
from app.policy import check_access

    app = FastAPI(title="Stockgate", version=__version__, openapi_url=None, dependencies=[Depends(check_access)])
```

Por último, borra los tres `if person["role"]` antiguos con su `raise`, en `staff_people`, `change_price` y `approve`. Las dos últimas ya no necesitan el parámetro `person`. Ejecuta las pruebas.

## Resultados esperados

Antes de la política, la función olvidada responde a todos:

```text
E       AssertionError: assert 200 == 401
```

Después de ella, las dos pruebas pasan, y una de M02 falla, `test_an_error_keeps_its_details_in_the_log`:

```text
E       assert 401 == 500
```

Esta es la mejor demostración de la lección. Esa prueba crea la dirección `/broken`, y nadie escribió una regla para ella, así que la política hizo su trabajo. Dale una regla a la prueba, que `monkeypatch` retira al final:

```python
from app import clock, policy


def test_an_error_keeps_its_details_in_the_log(portal, visitor, caplog, monkeypatch):
    monkeypatch.setitem(policy.RULES, "GET /broken", policy.ANYONE)
```

El resto de esa función queda igual. Ahora todo pasa, y el verificador sigue aceptando los dos fallos que cerraste.

## Errores comunes

Añadir "permite si no hay regla" para que las pruebas pasen: eso devuelve el valor por defecto antiguo. Comparar el texto de la dirección, como `startswith("/staff")`: una página nueva de los empleados en otro lugar se escapa, y también las pequeñas diferencias en el texto. La política usa la ruta que FastAPI ya eligió. Poner la empresa en esta tabla: la regla necesitaría el pedido, y no lo tiene.

## Seguridad

Desactivar `/docs` no es lo que protege el portal: las direcciones todavía se pueden adivinar, y ahora cada una tiene su regla. Solo deja de darles un mapa a los extraños. Si otros equipos necesitan la descripción, consérvala, con una regla que pida iniciar sesión.

## Actividad guiada

1. Alguien escribe `"GET /mail": ANYONE` por error. Predice qué recibe un visitante sin sesión, y qué recibe Ana. Pruébalo, lee el registro y deshazlo.
2. En la tabla, encuentra las reglas que cuestionarías en una revisión. Para cada una, escribe por qué es correcta, o qué cambiarías. Mira al menos `POST /logout`, `POST /webhooks/deliveries` y `POST /orders/{order_id}/tracking`.
3. Un colega pide: "Carla está de vacaciones, así que Ana aprueba sus propios pedidos esta semana", y propone la regla `"POST /orders/{order_id}/approval": PEOPLE`. ¿Qué abre esto, y a quién? Propón otro camino.

Compara con la [respuesta](../answers/README.es.md#un-solo-lugar-para-decidir).

## Resumen

Escribe quién puede usar cada dirección en una sola tabla, léela antes de cada función y rechaza lo que no está ahí. Así, una regla olvidada es una puerta cerrada y una queja, y no una fuga. La tabla no conoce los pedidos, así que la pregunta de la empresa sigue en `Orders`.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Separar las empresas](../separating-companies/README.es.md) · [Siguiente: Abusar de una regla de negocio](../abusing-a-business-rule/README.es.md)
