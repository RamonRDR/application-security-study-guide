# Validar en la frontera

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Aceptar solo la forma esperada y decir qué no resuelve la validación

## Prerrequisitos

[Datos que se convierten en código](../data-that-becomes-code/README.es.md).

## Conceptos

La frontera es el punto en que un valor entra en tu código. **Validar** ahí significa decir qué forma aceptas y rechazar el resto antes de que se ejecute cualquier otra línea. En una API, la respuesta habitual para un valor con la forma equivocada es 422.

Describe lo que se espera, nunca lo que está prohibido:

- **Tipo y límites:** el número de un pedido es un entero de 1 hasta el mayor que guarda la base de datos.
- **Opciones fijas:** una entrega es `sent` o `delivered`. El portal ya hace esto.
- **Formato:** un teléfono tiene dígitos, espacios y guiones.
- **Longitud:** todo texto tiene un máximo, incluso uno libre.

La validación hace raras las sorpresas, y no detiene las inyecciones. `O'Brien` es un nombre válido, y un comentario puede hablar de `<b>`. Un texto puede ser válido y aun así peligroso para un intérprete. Solo la separación de la última lección resuelve eso. El costo de una regla estricta es una persona real rechazada por error, así que usa reglas estrictas para los números y las opciones, y reglas generosas para los nombres.

## Ejemplos

Agrega dos pruebas a `tests/test_security.py` y mira cómo fallan:

```python
def test_a_number_that_the_database_cannot_keep(log_in):
    assert log_in("ana").get("/orders/" + "9" * 30).status_code == 422


def test_the_phone_is_a_phone(log_in):
    ana = log_in("ana")
    for phone in ("call me", "555-0100\n", "", "5" * 21):
        assert ana.post("/profile", data={"phone": phone}).status_code == 422
    assert "555-0101" in ana.get("/profile").text
```

En `app/orders.py`, agrega `Path` y `Query` al import y describe el número una vez, debajo de `router`:

```python
from fastapi import APIRouter, Form, HTTPException, Path, Query, Request, UploadFile
```

```python
# The largest whole number that SQLite keeps. Anything outside these limits is refused with 422.
OrderId = Annotated[int, Path(ge=1, le=2**63 - 1)]
```

Después cambia `order_id: int` por `order_id: OrderId` en las cinco funciones que tienen ruta. Deja `find_order` como está: la llama el código, no el visitante. En `orders`, limita también la búsqueda:

```python
def orders(request: Request, db: Database, person: Person,
           search: Annotated[str, Query(max_length=100)] = "") -> Response:
```

El perfil lee su formulario a mano, así que comprueba a mano. En `app/people.py`, `import re` al principio y después:

```python
PHONE = re.compile(r"[0-9][0-9 -]{2,18}[0-9]")
```

Y en `change_profile`, justo después de la línea que lee `form`:

```python
    if "phone" in form and not PHONE.fullmatch(str(form["phone"])):
        raise HTTPException(422, "The phone has digits, spaces and hyphens, such as 555-0100")
```

## Resultados esperados

Antes del cambio, el número terminaba en un error interno y el teléfono se guardaba:

```text
E       AssertionError: assert 500 == 422
E           AssertionError: assert 200 == 422
```

Después de él, las dos pruebas pasan. La comprobación va antes del bucle que guarda, así que un formulario rechazado no cambia nada. `fullmatch` compara el texto entero. Con `match` y un `$` al final, `555-0100` seguido de un salto de línea pasaría, porque [en Python `$` también acepta la posición anterior a un salto de línea final](https://docs.python.org/3/library/re.html). Y `[0-9]` acepta diez caracteres, mientras que `\d` acepta los dígitos de todos los alfabetos.

## Errores comunes

Confiar en `maxlength` o `required` en la página: ayudan a quien escribe, y un programa que envía la petición nunca los ve. Cortar un texto largo en vez de rechazarlo: la persona cree que todo se guardó. Repetir los límites en cada función: alguno se olvidará, así que dale un nombre a la regla.

## Seguridad

La prueba usa un número de 30 dígitos, porque eso basta para superar el límite. No pruebes un límite de longitud enviando gigabytes, ni siquiera a tu propio equipo.

## Actividad guiada

1. Dos entradas todavía aceptan el número enorme, ambas en `app/partners.py`: la dirección de `tracking` y el JSON que envía el transportista. Escribe una prueba para la segunda y corrige las dos. En un modelo de Pydantic, los límites van en `Field(ge=1, ...)`.
2. Elige una longitud máxima para el saludo y para un comentario, con un motivo. Pruébalas y aplícalas.
3. Predice: ¿qué fallos de M02 encuentra todavía el verificador después de todo esto? Ejecútalo con `M02`.

Compara con la [respuesta](../answers/README.es.md#validar-en-la-frontera).

## Resumen

En la frontera, di qué tipo, límites, opciones, formato y longitud aceptas, y rechaza el resto con 422. Esto elimina muchas sorpresas y ninguna inyección: un texto válido todavía puede ser peligroso para el intérprete que lo lee.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Datos que se convierten en código](../data-that-becomes-code/README.es.md) · [Siguiente: Inyección de SQL en el portal](../sql-injection-in-the-portal/README.es.md)
