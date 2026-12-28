# Terminar una sesión

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Terminar la sesión en el servidor al salir, al vencer y después de cambiar la contraseña

## Prerrequisitos

[Proteger la cookie de sesión](../protecting-the-session-cookie/README.es.md).

## Conceptos

Ana pulsa "Log out" en una computadora compartida. El portal le pide al navegador que borre la cookie, y aparece la página de inicio de sesión. En el servidor no cambió nada: la sesión sigue siendo una fila de la tabla. Si alguien copió la cookie antes, todavía abre el portal, y Ana no tiene ningún botón para impedirlo.

Una sesión termina cuando el servidor la rechaza. Debe ocurrir en cuatro casos:

- **La persona lo pide.** El logout borra la fila de este navegador. "Log out everywhere" borra todas las filas de la persona, para el caso de un teléfono perdido.
- **Nadie la usa.** Después de 30 minutos sin peticiones, deja de funcionar. Esto protege la computadora que quedó abierta.
- **Es demasiado vieja.** Después de 8 horas termina, aunque esté en uso. Sin este límite, un ladrón que envía una petición cada pocos minutos la conserva para siempre.
- **La contraseña cambió.** Tal vez la persona la cambió porque había otra dentro. Cambiar la cerradura y dejar al visitante en la sala no ayuda.

Los tiempos son una elección del negocio, no una ley. Los tiempos cortos protegen más y molestan más: un banco puede usar minutos, y un sitio de recetas puede usar semanas.

## Ejemplos

Una prueba no puede esperar 30 minutos. Reemplaza `clock.now` por un reloj que se mueve a mano. Añade esto a `tests/test_security.py`, con los dos imports al principio:

```python
import pytest
from app import clock


@pytest.fixture
def moving(monkeypatch):
    class Clock:
        time = 1_800_000_000

    monkeypatch.setattr(clock, "now", lambda: Clock.time)
    return Clock


def test_logout_ends_a_copy_of_the_cookie(portal, log_in):
    ana = log_in("ana")
    copy = with_cookie(portal, ana.cookies["stockgate_session"])
    ana.post("/logout")
    assert copy.get("/orders").status_code == 401


def test_an_idle_session_ends(log_in, moving):
    ana = log_in("ana")
    moving.time += 30 * 60
    assert ana.get("/orders").status_code == 401
```

En `app/database.py`, la sesión ahora recuerda cuándo empezó y cuándo se vio por última vez:

```sql
CREATE TABLE sessions (id TEXT PRIMARY KEY, person INTEGER NOT NULL REFERENCES people,
                       started INTEGER NOT NULL, seen INTEGER NOT NULL);
```

En `app/sessions.py`, añade los dos límites debajo de `COOKIE`, reemplaza `find_person` y añade `end_all`:

```python
IDLE = 30 * 60
LONGEST = 8 * 60 * 60


def find_person(db: sqlite3.Connection, request: Request) -> sqlite3.Row | None:
    """Return the person of a session that is still valid."""
    now = clock.now()
    session = hash_token(request.cookies.get(COOKIE, ""))
    person: sqlite3.Row | None = db.execute(
        "SELECT people.* FROM sessions JOIN people ON people.id = sessions.person"
        " WHERE sessions.id = ? AND sessions.seen > ? AND sessions.started > ?",
        (session, now - IDLE, now - LONGEST)).fetchone()
    if person is not None:
        db.execute("UPDATE sessions SET seen = ? WHERE id = ?", (now, session))
    return person


def end_all(db: sqlite3.Connection, person: int) -> None:
    db.execute("DELETE FROM sessions WHERE person = ?", (person,))
```

En `start`, el `INSERT` llena las dos columnas nuevas:

```python
    db.execute("INSERT INTO sessions (id, person, started, seen) VALUES (?, ?, ?, ?)",
               (hash_token(token), person, clock.now(), clock.now()))
```

En `app/access.py`, reemplaza `logout` y añade su versión mayor:

```python
@router.post("/logout")
def logout(request: Request, db: Database) -> Response:
    sessions.end(db, request)
    response = go_to("/login")
    response.delete_cookie(sessions.COOKIE)
    return response


@router.post("/logout/everywhere")
def logout_everywhere(db: Database, person: Person) -> Response:
    sessions.end_all(db, person["id"])
    response = go_to("/login")
    response.delete_cookie(sessions.COOKIE)
    return response
```

En `reset`, pon esta línea justo antes del último `return`:

```python
    sessions.end_all(db, person["id"])
```

En `app/templates/base.html`, añade el botón debajo del botón de logout:

```html
    <form method="post" action="/logout/everywhere"><button>Log out everywhere</button></form>
```

Borra la carpeta `data`, ejecuta las pruebas y pregunta al verificador por `session-survives-the-logout`.

## Resultados esperados

Antes de la corrección, las dos pruebas fallan por la misma razón, una sesión que el servidor todavía acepta:

```text
FAILED tests/test_security.py::test_logout_ends_a_copy_of_the_cookie - Assert...
FAILED tests/test_security.py::test_an_idle_session_ends - AssertionError: as...
```

Después de ella pasan, y el verificador no encuentra problemas. La prueba de 30 minutos tarda una fracción de segundo.

## Errores comunes

Vaciar la cookie de otra forma, como `max_age=0`: sigue siendo una orden al navegador, y la copia está en otro lugar. Escribir el plazo en la cookie: lo controla el visitante. Renovar `started` en cada petición: las 8 horas nunca llegan. Olvidar las filas viejas: una sesión vencida no funciona, pero su fila sigue en la tabla. Un servicio real las borra cada cierto tiempo.

## Seguridad

Cuando copies una cookie para probar el logout, usa tu propia sesión de práctica. En un incidente real, "salir de todos los lugares" es una de las primeras acciones: saca al atacante mientras buscas la causa.

## Actividad guiada

1. Escribe una prueba para el límite total: Ana abre `/orders` cada 20 minutos durante 8 horas. Antes de ejecutarla, escribe la lista de respuestas que esperas.
2. Escribe una prueba para "Log out everywhere": Ana tiene dos sesiones, y Bruno tiene una. ¿Quién debe iniciar sesión de nuevo?
3. Predice: Ana abre solo `/orders/999`, que responde 404, cada 10 minutos. ¿Qué recibe la tercera vez? Mira la función `database`, en `app/database.py`, antes de responder.

Compara con la [respuesta](../answers/README.es.md#terminar-una-sesión).

## Resumen

La cookie es una copia de la llave, y la cerradura está en el servidor. Termina la sesión ahí: en el logout, tras un tiempo sin uso, tras un tiempo total y cuando cambia la contraseña. Prueba el tiempo con un reloj que tú mueves.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Proteger la cookie de sesión](../protecting-the-session-cookie/README.es.md) · [Siguiente: Recuperación segura de contraseña](../safe-password-reset/README.es.md)
