# Limitar los intentos de contraseña

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Frenar los intentos sin dejar que un atacante bloquee al dueño de la cuenta

## Prerrequisitos

[Errores que hablan de más](../../m02/errors-that-say-too-much/README.es.md) y tu carpeta `my-stockgate`, con las correcciones de M02.

## Conceptos

El inicio de sesión de Stockgate acepta cualquier número de contraseñas equivocadas. Un atacante no las escribe al azar. Un programa envía primero las más comunes y después las que se filtraron de otros sitios. Un límite no mejora la contraseña, pero hace que la lista sea demasiado lenta de probar.

La pregunta difícil es qué contar:

| Contar por | Qué evita | Qué sale mal |
|---|---|---|
| Nombre | Muchos intentos contra una persona | Cualquiera que envíe cinco contraseñas equivocadas le cierra la puerta a Ana |
| Dirección | Una máquina contra muchas personas | Una oficina entera puede compartir una dirección |
| Nombre y dirección juntos | Una máquina contra una persona | Muchas direcciones, o una contraseña contra muchos nombres, todavía pasan |

Stockgate usa la tercera. No lo evita todo, y no le da al atacante un botón para bloquear a la dueña de la cuenta desde otra dirección.

Dos detalles deciden si el límite funciona. Cuenta el intento antes de comprobar la contraseña, para que las peticiones enviadas al mismo tiempo también se cuenten. Y guarda la cuenta aunque la respuesta sea un error: el portal solo guarda una petición que sale bien, y un inicio de sesión rechazado no sale bien.

## Ejemplos

Primero la demostración, en `tests/test_security.py`:

```python
def test_the_sixth_guess_waits(visitor):
    guess = {"name": "ana", "password": "wrong"}
    assert [visitor.post("/login", data=guess).status_code for _ in range(6)] == [401] * 5 + [429]
```

El límite necesita la hora. Crea `app/clock.py`, para que una prueba pueda cambiar el tiempo después:

```python
"""The time in seconds. Tests change it instead of waiting."""
import time


def now() -> int:
    return int(time.time())
```

Añade esta tabla a `TABLES`, en `app/database.py`:

```sql
CREATE TABLE tries (name TEXT NOT NULL, address TEXT NOT NULL, at INTEGER NOT NULL);
```

Crea `app/limits.py`:

```python
"""Slow down whoever guesses. The count belongs to one name and one address together."""
import sqlite3

from fastapi import HTTPException, Request

from app import clock

TRIES = 5
WINDOW = 15 * 60


def count_try(db: sqlite3.Connection, request: Request, name: str) -> None:
    """Count this try before checking the password, and refuse it when there were too many."""
    address = request.client.host if request.client else ""
    db.execute("DELETE FROM tries WHERE at <= ?", (clock.now() - WINDOW,))
    db.execute("INSERT INTO tries (name, address, at) VALUES (?, ?, ?)", (name, address, clock.now()))
    total, first = db.execute("SELECT COUNT(*), MIN(at) FROM tries WHERE name = ? AND address = ?",
                              (name, address)).fetchone()
    if total > TRIES:
        db.rollback()
        wait = first + WINDOW - clock.now()
        raise HTTPException(429, "Too many tries. Wait and try again", {"Retry-After": str(wait)})
    # Saved now, because a refused login ends in an error and the request saves nothing else.
    db.commit()


def forget_tries(db: sqlite3.Connection, request: Request, name: str) -> None:
    address = request.client.host if request.client else ""
    db.execute("DELETE FROM tries WHERE name = ? AND address = ?", (name, address))
```

En `app/access.py`, importa las dos funciones y cambia el comienzo de `login`. El resto de la función queda igual:

```python
from app.limits import count_try, forget_tries


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form()]) -> Response:
    count_try(db, request, name)
    person = db.execute("SELECT * FROM people WHERE name = ? AND password = ?",
                        (name, hash_password(password))).fetchone()
    if person is None:
        raise HTTPException(401, "Wrong name or password")
    forget_tries(db, request, name)
```

Una pregunta de M00 sigue abierta: ¿quién eligió la dirección? Cuando la conexión viene de `127.0.0.1`, Uvicorn cree en la cabecera `X-Forwarded-For`, que un proxy usa para decir quién es el visitante. Aquí no hay proxy, así que cualquier visitante puede escribirla y parecer alguien nuevo en cada intento. Desactiva eso en la última línea de `app/__main__.py`:

```python
uvicorn.run(create_app(), host="127.0.0.1", port=8000, proxy_headers=False)
```

Borra la carpeta `data`, porque las tablas cambiaron, y comprueba:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py unlimited-password-guesses
```

## Resultados esperados

Antes de la corrección, el sexto intento se trata como el primero:

```text
E       assert [401, 401, 401, 401, 401, 401] == [401, 401, 401, 401, 401, 429]
```

Después de ella, las pruebas pasan y el verificador no encuentra problemas. En el portal en marcha, la sexta contraseña equivocada recibe esta respuesta, acortada. La cabecera dice cuántos segundos hay que esperar:

```text
HTTP/1.1 429 Too Many Requests
retry-after: 900

{"detail":"Too many tries. Wait and try again"}
```

También enviamos siete intentos al portal en marcha, cada uno con una dirección local distinta en `X-Forwarded-For`. La primera línea es sin `proxy_headers=False`, y la segunda es con él:

```text
401 401 401 401 401 401 401
401 401 401 401 401 429 429
```

El verificador inicia el portal a su manera, así que no ve esa línea. La etapa 0.3 tiene una prueba para ella. Los comandos de este módulo se ejecutaron en Linux.

## Errores comunes

"no such table: tries" en la terminal: no borraste la carpeta `data`. Contar solo después de una respuesta equivocada: muchas peticiones al mismo tiempo pasan antes de la primera cuenta. Contar en una variable del programa: al reiniciar se pierde, y dos copias del programa cuentan por separado. Detrás de un proxy real, `proxy_headers=False` da a todos los visitantes la dirección del proxy: ahí, confía en la cabecera solo cuando viene de la dirección de ese proxy.

## Seguridad

Seis intentos bastan para demostrar que no hay límite. Nunca lo hagas con un inicio de sesión que no es tuyo: puedes bloquear a personas reales, y el dueño ve un ataque. La tabla guarda nombres y direcciones, que son datos personales, por eso los borra después de 15 minutos.

## Actividad guiada

1. Predice qué muestra la prueba si quitas la línea `db.commit()` de `count_try`. Después pruébalo y devuelve la línea.
2. Un colega prefiere contar solo por nombre, con `address = ""` en las dos funciones. El verificador lo acepta. Escribe la prueba que detecta el problema. Un atacante en otra dirección es `TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.2", 50000))`, con `from fastapi.testclient import TestClient` al principio.
3. ¿Más o menos cuántos intentos por hora puede hacer una dirección contra Ana? ¿Y 100 direcciones? ¿Qué ve tu límite cuando una máquina prueba una contraseña contra 1000 nombres? Propón una medida más y di qué cuesta.

Compara con la [respuesta](../answers/README.es.md#limitar-los-intentos-de-contraseña).

## Resumen

Cuenta cada intento antes de comprobarlo, por nombre y dirección juntos, guarda la cuenta aunque el inicio de sesión falle y di cuánto hay que esperar. El límite frena a una máquina contra una persona. Del resto se encargan las buenas contraseñas y un segundo factor.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Contraseñas que la gente puede usar](../passwords-people-can-use/README.es.md)
