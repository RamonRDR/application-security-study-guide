# Eventos que merecen una alerta

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Registrar eventos de seguridad sin secretos y crear una alerta que alguien leerá

## Prerrequisitos

[Comprobaciones de seguridad en el pipeline](../security-checks-in-the-pipeline/README.es.md). Opcional: [observabilidad](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m06/observability/README.es.md) en la guía de HTTP, sobre logs con un ID de petición.

## Conceptos

Tu portal rechaza los ataques de los últimos siete módulos, y no se lo cuenta a nadie. Alguien puede probar contraseñas toda la noche, y por la mañana solo hay una línea con `401`, sin un nombre. Este es el último fallo plantado, `attack-without-a-trace`. Aquí hay dos trabajos: escribir lo que pasó y lograr que alguien mire.

**Un evento** responde cuándo, qué, quién, desde dónde y sobre qué pedido. Registra los inicios de sesión, los cambios de una cuenta, las aprobaciones y los rechazos. Cuatro reglas:

- **Nunca el secreto, ni siquiera el equivocado.** Una contraseña equivocada es muchas veces la correcta con una letra cambiada, o la de otro sitio.
- **Solo un nombre que existe.** La gente escribe la contraseña en el campo del nombre. El log dice "a name that does not exist", y no lo que se escribió.
- **Un evento, una línea de JSON.** Un visitante que envía un salto de línea no puede inventar un segundo evento.
- **Con un final.** Los nombres y las direcciones son datos personales. Los nuestros se quedan 90 días, porque los ataques muchas veces se notan semanas después.

**Una alerta** no es un evento. Una contraseña equivocada es una mañana normal. Una alerta es una pequeña historia, como "muchos rechazos y después un inicio de sesión que funcionó", y dice qué hacer primero. Una alerta sin acción, o que suena todos los días, pronto se ignora.

## Ejemplos

La demostración, en `tests/test_security.py`. La fixture `caplog` de pytest tiene las líneas del log:

```python
def test_a_refused_login_leaves_a_trace(visitor, caplog):
    visitor.post("/login", data={"name": "ana", "password": "river-lamp-43"})
    assert "login_refused" in caplog.text
    assert "river-lamp" not in caplog.text
```

Crea `app/events.py`:

```python
"""The security log: what happened, when, from where and to whom. It never has a password, a code or a text of a form.

Each event is one line of JSON in `events/<day>.jsonl`, inside the data folder, and also in the common log.
"""
import json
import logging
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import Request

from app import clock

KEEP_DAYS = 90
# These refusals have a name of their own. The others are `request_refused`, with the address and the status.
NAMES = {
    ("POST /login", 401): "login_refused",
    ("POST /login", 429): "login_blocked",
    ("GET /feed/orders", 401): "feed_refused",
    ("POST /webhooks/deliveries", 401): "notice_refused",
}
log = logging.getLogger("stockgate.events")
one_at_a_time = threading.Lock()


def record(request: Request, event: str, who: str | None = None, **facts: str | int) -> None:
    """Write one event. If it cannot be written, the request fails: an action without a trace is not accepted."""
    person = getattr(request.state, "person", None)
    line = json.dumps({
        "at": datetime.fromtimestamp(clock.now(), UTC).isoformat(),
        "event": event,
        "who": who or (person["name"] if person else None),
        "from": request.client.host if request.client else None,
        **facts})
    folder: Path = request.app.state.folder / "events"
    with one_at_a_time:
        folder.mkdir(exist_ok=True)
        with (folder / f"{day(0)}.jsonl").open("a", encoding="utf-8") as file:
            file.write(line + "\n")
    log.warning("%s", line)


def record_refusal(request: Request, status: int) -> None:
    """Every refusal of the portal passes here, so a new function has a trace without anyone remembering it."""
    route = getattr(request.scope.get("route"), "path", None)
    if route is None:
        # The address does not exist. Programs that visit every machine cause these all day.
        return
    address = f"{request.method} {route}"
    event = NAMES.get((address, status))
    known = getattr(request.state, "person", None) is not None
    if event is None and not (status in (403, 413, 429, 503) or status == 404 and known):
        return
    facts: dict[str, str | int] = {"address": address, "status": status}
    if "order_id" in request.path_params:
        # What the visitor typed there, but never longer than a number.
        facts["order"] = str(request.path_params["order_id"])[:20]
    record(request, event or "request_refused", getattr(request.state, "tried", None), **facts)


def day(ago: int) -> str:
    return (datetime.fromtimestamp(clock.now(), UTC) - timedelta(days=ago)).strftime("%Y-%m-%d")


def delete_old(folder: Path) -> None:
    """The log has names and addresses of people, so it also has an end."""
    for file in (folder / "events").glob("????-??-??.jsonl"):
        if file.stem < day(KEEP_DAYS):
            file.unlink()
```

Llamar a `record` antes de cada `raise` funcionaría hasta que alguien olvide uno. Todos los rechazos del portal son una `HTTPException`, así que un solo lugar los ve todos. En `app/main.py`, agrega los imports, borra la marca del fallo y pon el handler dentro de `create_app`, después de `only_this_machine`:

```python
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler

from app.events import record, record_refusal


    @app.exception_handler(HTTPException)
    async def refusal(request: Request, error: HTTPException) -> Response:
        record_refusal(request, error.status_code)
        return await http_exception_handler(request, error)
```

En `only_this_machine`, agrega esta línea después de la que crea `reference`:

```python
            record(request, "internal_error", reference=reference)
```

En `app/access.py`, `login` ahora busca primero a la persona, para saber qué nombre se puede escribir. Agrega los dos imports y reemplaza la función:

```python
from app.events import delete_old as delete_old_events
from app.events import record


@router.post("/login")
def login(request: Request, db: Database, name: Annotated[str, Form(max_length=100)],
          password: Annotated[str, Form(max_length=1000)], code: Annotated[str, Form(max_length=10)] = "") -> Response:
    person = db.execute("SELECT * FROM people WHERE name = ?", (name,)).fetchone()
    # People sometimes type the password in the field of the name, so the log only receives a name that exists.
    request.state.tried = person["name"] if person else "a name that does not exist"
    count_try(db, request, name)
    with PASSWORDS.one():
        right = check_password(password, person["password"] if person else None)
    # One answer for every mistake, so that nobody learns which part was right.
    if not right or person is None or (
            person["second_factor"] and not use_code(db, person["id"], person["second_factor"], code)):
        raise HTTPException(401, "Wrong name, password or code")
    if is_old(person["password"]):
        # Only now the portal knows the password, so this is the moment to store it in the new way.
        db.execute("UPDATE people SET password = ? WHERE id = ?", (hash_password(password), person["id"]))
    delete_old(db)
    delete_old_events(request.app.state.folder)
    record(request, "login_accepted", person["name"])
    forget_tries(db, request, name)
    response = go_to("/orders")
    sessions.start(db, request, response, person["id"])
    return response
```

Las otras acciones necesitan una línea cada una. Donde la función todavía no recibe `request: Request` (`logout_everywhere`, `reset` y `approve`), agrégalo como primer parámetro. Agrega también `from app.events import record` en los otros dos archivos:

```python
# app/access.py
record(request, "sessions_ended")                      # logout_everywhere, after sessions.end_all
record(request, "reset_asked", person["name"])         # forgot, the first line inside the if
record(request, "password_changed", person["name"])    # reset, before the return
# app/second_factor.py
record(request, "second_factor_on")                    # turn_on, before the return
record(request, "second_factor_off")                   # turn_off, before the return
# app/orders.py
record(request, "price_approved", order=order_id, price=price)    # approve, before the return
```

Ahora el lector. `app/alerts.py` lee el archivo de uno o más días. Esta es una de sus cuatro historias, y la función `close` entrega los eventos de la misma persona en los últimos 10 minutos:

```python
    for name, group in close([event for event in events if event in refused or event["event"] == "login_accepted"], "who"):
        tries = sum(event in refused for event in group)
        if group[-1]["event"] == "login_accepted" and tries >= 4:
            found.append(f"{name} entered after {tries} refused logins. Ask {name} by another channel, and end the sessions")
```

Las otras tres tienen la misma forma. Copia el archivo y las pruebas de la etapa y léelos:

```bash
cp ../application-security-study-guide/stockgate/1.0/app/alerts.py app/
cp ../application-security-study-guide/stockgate/1.0/tests/test_events.py tests/
```

El portal ahora escribe en una carpeta nueva, `events`, dentro de la carpeta de los datos. Si tienes una prueba de M07 que lista todos los archivos de ahí, como `test_a_name_is_never_a_path`, tiene que ignorar esa carpeta. Agrega la línea después de la que arma la lista `files`:

```python
    files = [file for file in files if not file.startswith("events/")]
```

Ejecuta las pruebas y el verificador, y después ataca tu propio portal. En el navegador, entra como Ana con una contraseña equivocada cuatro veces y después con la correcta. En otra terminal, con la fecha de hoy en el nombre del archivo (la fecha está en UTC):

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py attack-without-a-trace
python -m app.alerts data/events/2026-12-28.jsonl
```

## Resultados esperados

Antes del cambio, el verificador dice `attack-without-a-trace: the attack still works`. Después:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

El archivo tiene una línea para cada inicio de sesión. Estas son el último rechazo y el inicio de sesión que funcionó, y después la respuesta de las alertas:

```text
{"at": "2026-12-28T19:42:59+00:00", "event": "login_refused", "who": "ana", "from": "127.0.0.1", "address": "POST /login", "status": 401}
{"at": "2026-12-28T19:43:00+00:00", "event": "login_accepted", "who": "ana", "from": "127.0.0.1"}

ALERT: ana entered after 4 refused logins. Ask ana by another channel, and end the sessions
1 alert(s)
```

## Errores comunes

Escribir el evento con `info`: la configuración común de Python solo muestra advertencias, así que la línea nunca aparece. Escribir el nombre antes de saber que existe. Registrar cada página que se abre: la línea importante desaparece entre miles. Una alerta que solo dice "actividad sospechosa". Creer que el portal lee las alertas por ti: `app.alerts` funciona cuando alguien lo ejecuta, así que un servicio real necesita un horario y una persona de guardia.

## Seguridad

Ataca solo tu propio portal. El log es sensible: dice quién trabaja cuándo, y desde dónde. Dale acceso a pocas personas. Y quien controla el equipo puede borrar el log, así que un servicio real envía una copia a otro lugar, donde el portal puede agregar líneas y no borrarlas.

## Actividad guiada

1. Para cada caso, decide: ningún registro, un evento, o un evento y una alerta. Escribe la primera acción de cada alerta: (a) una contraseña equivocada; (b) Ana desactiva el segundo factor; (c) un programa pide `/wp-login.php`, que no existe; (d) tres avisos de entrega con una firma equivocada en cinco minutos; (e) Carla aprueba un precio; (f) alguien entra como Bruno después de cuatro rechazos.
2. Prueba una contraseña equivocada para Bruno seis veces en tu portal. Predice los eventos y las alertas, y después mira. ¿Estás de acuerdo con la regla?
3. Un atacante que conoce los 10 minutos prueba una contraseña cada 11 minutos. Propón una historia que vea a ese atacante y di a qué persona normal también acusaría.

Compara con la [respuesta](../answers/README.es.md#eventos-que-merecen-una-alerta).

## Resumen

Registra quién, qué, cuándo, desde dónde y qué pedido, en un solo lugar y sin ningún secreto. Convierte unas pocas historias en alertas, cada una con una primera acción y un lector. Un umbral bajo cansa a la gente, y uno alto calla durante el ataque. Ajústalo con días reales.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Comprobaciones de seguridad en el pipeline](../security-checks-in-the-pipeline/README.es.md) · [Siguiente: Recibir el aviso de un fallo](../receiving-a-report/README.es.md)
