# Identificadores de sesión

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Sustituir una sesión predecible por una aleatoria y renovarla al iniciar sesión

## Prerrequisitos

[Contraseñas que la gente puede usar](../passwords-people-can-use/README.es.md).

## Conceptos

Después de iniciar sesión, el navegador no vuelve a enviar la contraseña. Envía una cookie con el identificador de una sesión, y el portal cree que quien tiene el identificador es la persona. Durante algunas horas, este valor vale tanto como la contraseña.

En Stockgate los identificadores son 1, 2, 3, porque SQLite numera las filas. Ana recibe el 2 y no necesita ninguna herramienta para saber que el 1 existe. Un buen identificador tiene tres propiedades:

- **Nadie puede adivinarlo.** `secrets.token_urlsafe(32)` toma 32 bytes aleatorios, 256 bits, del sistema operativo. No hay nada que contar ni nada que calcular.
- **La base de datos no lo revela.** El portal guarda solo el SHA-256 del identificador. Quien lee una copia de la base de datos no puede usar las sesiones abiertas.
- **El inicio de sesión lo crea.** Cada inicio de sesión tiene un valor nuevo, elegido por el servidor, y la sesión anterior de ese navegador termina.

La tercera evita la fijación de sesión. Algunos sistemas dan un identificador a cada visitante y lo mantienen después del inicio de sesión. Ahí, un atacante planta un identificador conocido en el navegador de la víctima, espera a que inicie sesión y usa el mismo valor. Stockgate nunca hizo esto, y la nueva prueba lo mantiene así.

¿Por qué un hash rápido es bueno aquí y malo para las contraseñas? Una contraseña viene de un mundo pequeño, el de las palabras que le gustan a la gente, y un hash rápido permite probar ese mundo deprisa. Nadie puede probar 256 bits aleatorios, a ninguna velocidad. Las contraseñas del portal todavía usan un hash rápido, y M06 lo cambia.

## Ejemplos

La demostración, en `tests/test_security.py`. Si no tienes el import de `TestClient` de la primera lección, añádelo al principio:

```python
from fastapi.testclient import TestClient


def with_cookie(portal, value):
    return TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.1", 50000),
                      cookies={"stockgate_session": value})


def test_a_session_cannot_be_guessed(portal, log_in):
    log_in("carla")
    assert with_cookie(portal, "1").get("/profile").status_code == 401
```

En `app/database.py`, el identificador de `sessions` ahora es un texto:

```sql
CREATE TABLE sessions (id TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people);
```

Reúne todo lo de las sesiones en un solo lugar, `app/sessions.py`:

```python
"""Sessions: a random identifier for the browser, and only its hash in the database."""
import hashlib
import os
import secrets
import sqlite3

from fastapi import Request
from fastapi.responses import Response

from app import clock

COOKIE = "stockgate_session"


def hash_token(token: str) -> str:
    """A fast hash is enough here, because nobody can guess 256 random bits. Passwords are different."""
    return hashlib.sha256(token.encode()).hexdigest()


def start(db: sqlite3.Connection, request: Request, response: Response, person: int) -> None:
    """Every login has a new identifier, and the old one of this browser stops working."""
    end(db, request)
    token = secrets.token_urlsafe(32)
    db.execute("INSERT INTO sessions (id, person) VALUES (?, ?)", (hash_token(token), person))
    # PLANTED FLAW: cookie-readable-by-scripts
    response.set_cookie(COOKIE, token)


def find_person(db: sqlite3.Connection, request: Request) -> sqlite3.Row | None:
    """Return the person of the session of this browser."""
    person: sqlite3.Row | None = db.execute(
        "SELECT people.* FROM sessions JOIN people ON people.id = sessions.person WHERE sessions.id = ?",
        (hash_token(request.cookies.get(COOKIE, "")),)).fetchone()
    return person


def end(db: sqlite3.Connection, request: Request) -> None:
    """End the session of this browser on the server."""
    db.execute("DELETE FROM sessions WHERE id = ?", (hash_token(request.cookies.get(COOKIE, "")),))
```

Las próximas lecciones usan los imports `os` y `clock`. En `app/access.py`, añade `from app import sessions`, borra la línea `COOKIE = "stockgate_session"`, escribe `sessions.COOKIE` en lugar de `COOKIE` en `logout` y reemplaza `current_person`:

```python
def current_person(request: Request, db: Database) -> sqlite3.Row:
    person = sessions.find_person(db, request)
    if person is None:
        raise HTTPException(401, "Log in first")
    return person
```

En `login`, todo lo que sigue a `forget_tries` queda así:

```python
    response = go_to("/orders")
    sessions.start(db, request, response, person["id"])
    return response
```

Borra la carpeta `data`, ejecuta las pruebas y pregunta al verificador por `predictable-session`.

## Resultados esperados

Antes de la corrección, un visitante que nunca inició sesión abre el perfil de Carla con la cookie `1`:

```text
E       AssertionError: assert 200 == 401
```

Después de ella, el verificador no encuentra problemas. Este es un inicio de sesión en el portal en marcha: primero la cookie del navegador, y después la fila de la base de datos. Los valores cambian cada vez:

```text
set-cookie: stockgate_session=i73b-1GnLRA0ad8W7iDsA0YIdzGDvw_0a4EGWm13MRU; Path=/; SameSite=lax
('8fcd667ad71fb9e35b11c8083861252cc39a3e898e0f08f48af86c612e0850b1', 2)
```

El segundo valor no abre nada. El navegador tendría que enviar un texto cuyo hash fuera ese.

## Errores comunes

Empezar los números en 70000: Ana sigue restando uno. Usar el hash del nombre, o la hora del inicio de sesión: los dos se pueden calcular. Usar el módulo `random`: está hecho para juegos y simulaciones, y M06 muestra por qué. `NameError` con el nombre `COOKIE`: quedó un uso de él en `access.py`.

## Seguridad

El identificador es un secreto mientras la sesión vive. No lo pongas en una dirección, en un registro ni en la captura de pantalla de un informe. El de arriba es de una sesión de práctica que ya no existe.

## Actividad guiada

1. Para cada identificador, di si un atacante puede encontrar la sesión de Carla, y cómo: `carla-20261228`; el SHA-256 de `carla`; un número aleatorio de 1 a 1000000; `secrets.token_urlsafe(32)`.
2. Escribe la prueba `test_a_new_login_ends_the_old_session`: Ana inicia sesión dos veces en el mismo navegador, recibe otro identificador, y el primero deja de funcionar. La cookie está en `ana.cookies["stockgate_session"]`.
3. Quita la línea `end(db, request)` de `start` y ejecuta tu prueba. ¿Qué parte falla? Devuelve la línea.

Compara con la [respuesta](../answers/README.es.md#identificadores-de-sesión).

## Resumen

Quien tiene el identificador es la persona. Así que tómalo de `secrets`, guarda solo su hash y crea uno nuevo en cada inicio de sesión. Un hash rápido sirve para un valor aleatorio largo, y nunca para una contraseña.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Contraseñas que la gente puede usar](../passwords-people-can-use/README.es.md) · [Siguiente: Proteger la cookie de sesión](../protecting-the-session-cookie/README.es.md)
