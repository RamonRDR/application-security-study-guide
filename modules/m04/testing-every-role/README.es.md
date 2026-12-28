# Probar cada rol

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Generar las pruebas a partir de una tabla de roles y rutas y detectar una ruta nueva sin regla

## Prerrequisitos

[Abusar de una regla de negocio](../abusing-a-business-rule/README.es.md). Opcional: [probar la autenticación](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m07/testing-auth/README.es.md) en la guía de FastAPI.

## Conceptos

La política tiene 28 reglas, y hay tres tipos de visitante: nadie, un proveedor y los empleados. Son 84 preguntas, y tus pruebas hacen solo algunas. Nadie escribe las otras a mano, y una regla cambiada por error, de `STAFF` a `PEOPLE`, es una palabra en un archivo largo.

La idea es escribir una tabla y dejar que pytest haga las pruebas. Cada línea tiene una dirección y la respuesta que cada rol debe recibir. Dos decisiones hacen útil la tabla:

- **Se escribe a mano.** Si la prueba tomara las reglas de `policy.py`, compararía el archivo consigo mismo. Una regla equivocada se volvería una expectativa equivocada, y la prueba quedaría verde.
- **Otra prueba busca lo que falta.** Le pide a la aplicación su lista real de direcciones y la compara con la tabla y con la política. Una dirección nueva la hace fallar, hasta que alguien decida quién puede usarla.

El costo: un cambio de regla se escribe dos veces. Aquí la repetición es la defensa, porque un error tendría que ocurrir de la misma manera en dos lugares.

## Ejemplos

Crea `tests/test_access.py`, con solo cuatro direcciones por ahora:

```python
import pytest
from fastapi.routing import iter_route_contexts

from app import policy

# The door opened. What the function did with an empty request does not matter here.
OPEN = {200, 404, 422}
ALL = {"nobody": OPEN, "ana": OPEN, "carla": OPEN}
PEOPLE = {"nobody": {401}, "ana": OPEN, "carla": OPEN}
TABLE = [
    ("GET", "/health", ALL),
    ("GET", "/orders", PEOPLE),
    ("GET", "/staff/people", {"nobody": {401}, "ana": {403}, "carla": OPEN}),
    ("GET", "/feed/orders", {"nobody": {401}, "ana": {401}, "carla": {401}}),
]


@pytest.mark.parametrize("who", ["nobody", "ana", "carla"])
@pytest.mark.parametrize("method, path, expected", TABLE, ids=[f"{method} {path}" for method, path, _ in TABLE])
def test_every_role_on_every_address(visitor, log_in, method, path, expected, who):
    browser = visitor if who == "nobody" else log_in(who)
    assert browser.request(method, path.replace("{order_id}", "2")).status_code in expected[who]


def test_no_address_is_missing_from_the_table(portal):
    found = {(method, route.path) for route in iter_route_contexts(portal.routes) for method in route.methods or ()}
    assert found == {(method, path) for method, path, _ in TABLE}
    assert {f"{method} {path}" for method, path in found} == set(policy.RULES)
```

La línea del feed parece extraña. Ningún rol entra, ni los empleados, porque esa dirección pide una clave, y una persona no la tiene.

`iter_route_contexts` da las direcciones reales, también las que vienen de routers. FastAPI [la añadió](https://github.com/fastapi/fastapi/pull/15785) para programas que necesitan esta lista, porque la estructura de `routes` es un detalle interno. No encontramos una página sobre ella en la documentación principal, así que puede cambiar: si una actualización de FastAPI rompe esta prueba, mira ahí primero.

```bash
python -m pytest -q tests/test_access.py
```

## Resultados esperados

Cuatro líneas se convirtieron en doce pruebas, y pasan. La otra prueba nombra las direcciones sin línea (salida acortada):

```text
E         Extra items in the left set:
E         ('POST', '/orders/{order_id}/price')
E         ('POST', '/webhooks/deliveries')
E         ('GET', '/profile')
1 failed, 12 passed in 0.31s
```

La primera actividad completa la tabla. El archivo de la etapa, con la tabla entera y algunas pruebas más, ejecutó 94 pruebas en unos 2 segundos en nuestra máquina.

## Errores comunes

Esperar exactamente 200 en todo: un formulario vacío recibe 422, y la prueba hablaría del formulario y no de la puerta. Aceptar "cualquier cosa menos 403": un 500 pasaría. Llenar la tabla copiando lo que responde el portal: anotas los fallos como si fueran reglas. Pensar que esta tabla basta: usa un pedido de la empresa de Ana, así que no dice nada sobre los pedidos de Bruno.

## Seguridad

Estas pruebas envían cada petición a cada dirección, también a las que cambian datos. Es seguro porque cada prueba tiene su propia carpeta temporal. Nunca apuntes una tabla así a un sistema en uso, ni siquiera al tuyo: una de las líneas cierra sesiones, y otra aprueba un pedido.

## Actividad guiada

1. Completa la tabla, hasta que `test_no_address_is_missing_from_the_table` pase. Decide cada línea por lo que quiere Nortefrio, sin abrir `policy.py`. Cuando una prueba falle, pregunta primero qué lado está mal. Después compara con la etapa y quédate con su archivo, que también tiene los campos y los estados:

```bash
cp ../application-security-study-guide/stockgate/0.4/tests/test_access.py tests/
python -m pytest -q
```

2. Para cada error, predice qué prueba lo nota y después pruébalo: (a) la regla de `GET /staff/people` pasa a ser `PEOPLE`; (b) alguien crea `GET /staff/export`, con los teléfonos, y le da la regla `PEOPLE` en la política; (c) en `app/store.py`, la regla del proveedor pasa a ser `1 = 1`.
3. Nortefrio quiere un rol `auditor`, que lee todos los pedidos y no cambia nada. Antes de cualquier código, escribe la lista de lo que cambia: en la tabla de pruebas, en la política, en `Orders` y en las páginas. ¿Qué error sería el más peligroso?

Compara con la [respuesta](../answers/README.es.md#probar-cada-rol).

## Resumen

Escribe a mano una tabla de roles y direcciones, deja que genere las pruebas y añade una prueba que la compare con las direcciones reales. Así, una función nueva empieza con una prueba en rojo y una decisión. La empresa, los campos y los estados todavía necesitan sus propias pruebas.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Abusar de una regla de negocio](../abusing-a-business-rule/README.es.md) · [Siguiente: Revisar el control de acceso](../reviewing-access-control/README.es.md)
