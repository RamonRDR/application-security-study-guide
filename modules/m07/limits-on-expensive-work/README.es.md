# Límites para el trabajo costoso

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar la petición que más cuesta y limitarla antes de que detenga el servicio

## Prerrequisitos

[Webhooks firmados](../signed-webhooks/README.es.md).

## Conceptos

Un atacante no siempre quiere tus datos. A veces basta con que nadie pueda trabajar. Y ni siquiera hace falta un atacante: un transportista lento en un lunes con mucho trabajo hace lo mismo. La pregunta es qué le hace hacer al servidor una petición barata.

En el portal, tres peticiones cuestan mucho más que las otras:

| Petición | Qué gasta | Límite |
|---|---|---|
| Un inicio de sesión, también uno equivocado | Procesador y 16 MB, por decisión nuestra en M06 | 4 a la vez |
| Una página de seguimiento | Un hilo que espera hasta algunos segundos | 4 a la vez |
| Un cuerpo enorme | El disco, antes de que nuestro código vea el archivo | Unos 5 MB |

Las funciones del portal comparten [40 hilos](https://www.starlette.dev/threadpool/). Cuando 40 personas esperan al mismo transportista lento, la página de pedidos se queda sin hilo. Por eso cada trabajo costoso recibe pocos lugares. Quien no encuentra ninguno espera un poco, y después recibe [503 con `Retry-After`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/503): "ahora no". Es mejor rechazar a algunos que detenerse para todos.

Hay una cosa más que una petición puede retener: la base de datos. SQLite acepta un escritor a la vez, y cada visita escribe la hora de su sesión. Mientras `tracking` espera al transportista con ese cambio abierto, nadie más puede escribir. Por eso guarda primero y llama después.

## Ejemplos

Primero mide. Con el portal en ejecución, en otra terminal:

```bash
python ../application-security-study-guide/practice/m07/limits-on-expensive-work/measure.py
```

Hace una petición de cada tipo, cinco veces, y después 60 inicios de sesión equivocados juntos, con nombres que no existen. Anota los números. La demostración, en `tests/test_security.py`:

```python
import sqlite3

from app import limits


def test_a_huge_request_is_refused(visitor, log_in, monkeypatch):
    ana = log_in("ana")
    monkeypatch.setattr(limits, "LARGEST_BODY", 5000)
    assert send(ana, "large.pdf", PDF + b"a" * 5000) == 413
    assert visitor.post("/webhooks/deliveries", content=b"a" * 6000).status_code == 413


def test_expensive_work_waits_for_its_turn(visitor, log_in, monkeypatch):
    ana, form = log_in("ana"), {"name": "ana", "password": "ana-practice"}
    busy = limits.Turns(places=1, seconds=0)
    monkeypatch.setattr("app.access.PASSWORDS", busy)
    monkeypatch.setattr("app.partners.OUTGOING", busy)
    with busy.one():
        answer = visitor.post("/login", data=form)
        assert (answer.status_code, answer.headers["retry-after"]) == (503, "5")
        assert track(ana, "https://tracking.example/").status_code == 503
        assert ana.get("/orders").status_code == 200
    assert visitor.post("/login", data=form).status_code == 200


def test_a_slow_carrier_does_not_hold_the_database(portal, log_in, monkeypatch):
    def read_page(address):
        with closing(sqlite3.connect(portal.state.folder / "stockgate.db", timeout=0)) as other, other:
            other.execute("UPDATE orders SET item = 'Changed during the call' WHERE id = 2")
        return "slow"

    ana = log_in("ana")
    monkeypatch.setattr("app.partners.read_page", read_page)
    assert track(ana, "https://tracking.example/").status_code == 200
    assert "Changed during the call" in ana.get("/orders").text
```

Agrega esto a `app/limits.py`, con los imports al inicio:

```python
import threading
from collections.abc import Iterator
from contextlib import contextmanager

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app import clock, documents

# The largest document, and some space for the rest of the form.
LARGEST_BODY = documents.LARGEST + 100_000


class Turns:
    """A few places for a kind of work. Who finds none waits a little, and then receives 503."""

    def __init__(self, places: int, seconds: float) -> None:
        self.places, self.seconds = threading.BoundedSemaphore(places), seconds

    @contextmanager
    def one(self) -> Iterator[None]:
        if not self.places.acquire(timeout=self.seconds):
            raise HTTPException(503, "The portal is busy. Try again in a moment", {"Retry-After": "5"})
        try:
            yield
        finally:
            self.places.release()


# Each password costs 16 MB of memory and a processor. Each call to a carrier can hold a thread for seconds.
PASSWORDS = Turns(places=4, seconds=5)
OUTGOING = Turns(places=4, seconds=1)


class LimitBody:
    """Refuse a body that is too large before it fills the disk. The parser of forms has no limit for a file."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        received = 0

        async def counted() -> Message:
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > LARGEST_BODY:
                raise HTTPException(413, "The request is too large")
            return message

        await self.app(scope, counted, send)
```

En `app/access.py`, importa `PASSWORDS` de `app.limits`. En `login`, la línea de `check_password` pasa a ser la primera parte. En `reset`, la línea de `UPDATE people` pasa a ser la segunda:

```python
    with PASSWORDS.one():
        right = check_password(password, person["password"] if person else None)
```

```python
    with PASSWORDS.one():
        new = hash_password(password)
    db.execute("UPDATE people SET password = ? WHERE id = ?", (new, person["id"]))
```

En `app/partners.py`, importa `OUTGOING` de `app.limits`. En `tracking`, las líneas `try:` y `text = read_page(address)` pasan a ser:

```python
    # Give the database back before the call. While this request holds it, nobody else can write.
    db.commit()
    try:
        with OUTGOING.one():
            text = read_page(address)
```

En `app/main.py`, importa `LimitBody` de `app.limits` y pon esto debajo de `carriers()`:

```python
    app.add_middleware(LimitBody)
```

Ejecuta las pruebas, inicia el portal de nuevo y mide otra vez.

## Resultados esperados

Antes, en nuestro equipo Linux con 4 procesadores:

```text
GET /health        1.6 ms
GET /orders        2.3 ms
GET /orders/1      2.3 ms
POST /login      163.3 ms
60 logins together: {401: 60}, in 3.0 s
ana waited 1.7 s for her orders
```

Y después:

```text
GET /health        1.4 ms
GET /orders        1.9 ms
GET /orders/1      2.2 ms
POST /login      149.0 ms
60 logins together: {401: 60}, in 2.6 s
ana waited 0.9 s for her orders
```

Un inicio de sesión cuesta unas 70 veces una página de pedidos. Los inicios de sesión no se volvieron más rápidos: los procesadores hacen el mismo trabajo. Lo que cambió fue Ana. En tres ejecuciones, esperó de 1.2 a 1.7 segundos antes, y de 0.8 a 0.9 después. Todavía espera, porque los inicios de sesión que están en la fila también retienen hilos. Tus números serán distintos. Las tres pruebas fallaban antes del cambio, una de ellas con este mensaje:

```text
sqlite3.OperationalError: database is locked
```

## Errores comunes

Hacer más rápido el hash de la contraseña para ganar tiempo: el atacante de M06 también gana. Poner el límite solo en el tamaño del documento, después de leer el formulario: el disco ya recibió todo. Olvidar devolver el lugar después de un error: después de cuatro errores, nadie entra, y por eso `one` usa `finally`. Esperar un lugar sin fin: la fila de personas se vuelve el nuevo problema.

## Seguridad

El programa envía 60 peticiones, solo a `127.0.0.1`. No midas un sistema que no es tuyo, y no midas uno real de tu equipo sin avisar a quienes lo cuidan. Para el servicio, una prueba de carga y un ataque se ven iguales.

## Actividad guiada

1. Predice qué muestra `measure.py` con `PASSWORDS = Turns(places=1, seconds=5)`, usando el tiempo de un inicio de sesión. Pruébalo, y vuelve a poner el 4.
2. El portal ahora corre como 8 procesos, detrás de un proxy. ¿Cuántos inicios de sesión se calculan a la vez? Para cada límite (lugares, tamaño del cuerpo, intentos de contraseña), di si debe vivir en el portal, en el proxy o en los dos.
3. Borra `db.commit()` de `tracking` y ejecuta las pruebas. Después describe qué ve Bruno en el portal real mientras el transportista de Ana está lento.

Compara con la [respuesta](../answers/README.es.md#límites-para-el-trabajo-costoso).

## Resumen

Mide qué petición hace trabajar más al servidor. Dale pocos lugares, una espera corta y un rechazo claro. Limita el cuerpo antes de que se guarde, y no retengas nada que otros necesiten mientras esperas a alguien de fuera.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Webhooks firmados](../signed-webhooks/README.es.md) · [Siguiente: Fallar de forma segura](../failing-safely/README.es.md)
