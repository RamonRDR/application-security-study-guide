# Webhooks firmados

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Aceptar un aviso solo cuando está firmado, es reciente y es nuevo

## Prerrequisitos

[Un cliente externo seguro](../a-safe-outgoing-client/README.es.md). Opcional: [webhooks](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m06/webhooks/README.es.md) en la guía de HTTP.

## Conceptos

Esta fue la primera amenaza de tu modelo en M01. Cualquiera que conozca la dirección `/webhooks/deliveries` envía `{"order": 1, "status": "delivered"}`, y un pedido que nunca salió parece entregado. El transportista es un programa. No tiene sesión, y su dirección en la red puede cambiar. Así que cada aviso debe llevar su propia prueba.

Los dos lados comparten una clave, y el transportista envía un HMAC, como elegiste en M06. Usamos los encabezados de [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md), para que nadie invente un formato: `webhook-id`, `webhook-timestamp` y `webhook-signature`. El portal hace tres preguntas:

- **¿Está firmado?** El HMAC cubre el identificador, la hora y el cuerpo, unidos con puntos. Cubre los bytes exactos del cuerpo, así que calculamos antes de que cualquier parser los toque.
- **¿Es reciente?** Una firma vale para siempre. La hora no: aceptamos cinco minutos de diferencia.
- **¿Es nuevo?** Dentro de esos cinco minutos, una copia todavía sirve. Por eso el portal anota cada identificador y hace el trabajo solo una vez.

El identificador y el cambio del pedido se guardan en la misma transacción. Si el cambio se rechaza, el identificador no se gasta, y el transportista puede intentarlo de nuevo después. Un aviso repetido recibe 200, porque un error haría que el transportista lo enviara otra vez.

La firma demuestra quién envió el aviso. No demuestra que la caja llegó. Las reglas de M04 sobre los estados todavía corren después.

## Ejemplos

Las pruebas necesitan firmar como el transportista. En `tests/conftest.py`, agrega los imports a los otros, y el resto al final:

```python
import base64
import hmac
import json

from app import clock

CARRIER_KEY = secrets.token_urlsafe(32)


def signed(notice, identifier="notice-1", key=CARRIER_KEY, moment=None):
    """What the carrier sends. It has its own code, so a mistake in the portal is not repeated here."""
    body, when = json.dumps(notice).encode(), str(clock.now() if moment is None else moment)
    seal = base64.b64encode(hmac.digest(key.encode(), f"{identifier}.{when}.".encode() + body, "sha256")).decode()
    return {"content": body, "headers": {
        "webhook-id": identifier, "webhook-timestamp": when, "webhook-signature": "v1," + seal}}


@pytest.fixture
def carrier_notice():
    return signed
```

En la fixture `portal`, debajo de los otros `setenv`:

```python
    monkeypatch.setenv("STOCKGATE_CARRIER_KEYS", CARRIER_KEY)
```

La demostración, en `tests/test_security.py`:

```python
def test_a_notice_is_signed_recent_and_new(visitor, log_in, carrier_notice):
    def deliver(notice):
        answer = visitor.post("/webhooks/deliveries", **notice)
        return answer.status_code, answer.json().get("status")

    delivered = {"order": 1, "status": "delivered"}
    good = carrier_notice(delivered)
    refused = [
        {"content": good["content"]},
        {**good, "content": good["content"].replace(b"1", b"3")},
        {**good, "headers": {**good["headers"], "webhook-id": "notice-2"}},
        carrier_notice(delivered, key="k" * 32),
        carrier_notice(delivered, moment=clock.now() - 6 * 60),
    ]
    assert [deliver(notice)[0] for notice in refused] == [401] * 5
    assert "12000 cents, approved" in log_in("ana").get("/orders/1").text
    assert [deliver(good), deliver(good)] == [(200, "received"), (200, "already received")]


def test_a_refused_change_does_not_use_the_notice(visitor, log_in, carrier_notice):
    notice = carrier_notice({"order": 2, "status": "sent"})
    assert visitor.post("/webhooks/deliveries", **notice).status_code == 409
    log_in("carla").post("/orders/2/approval", data={"price": "3500"})
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "received"}
```

En `app/settings.py`, agrega `CARRIER_KEYS = "STOCKGATE_CARRIER_KEYS"` al lado de `CARRIERS`. Después crea `app/signatures.py`:

```python
"""Notices of the carrier: signed, recent and new.

The headers are the ones of Standard Webhooks (https://www.standardwebhooks.com). The signature covers the
identifier, the time and the body, so none of them can change on the way.
"""
import base64
import hmac
import sqlite3

from fastapi import HTTPException, Request

from app import clock
from app.settings import CARRIER_KEYS, is_one_of, keys

# How far the two clocks may be from each other.
TOLERANCE = 5 * 60
LONGEST_ID = 100


def sign(key: str, notice: str, moment: str, body: bytes) -> str:
    text = f"{notice}.{moment}.".encode() + body
    return "v1," + base64.b64encode(hmac.digest(key.encode(), text, "sha256")).decode()


async def signed_notice(request: Request) -> tuple[str, bytes]:
    """Return the identifier and the body, exactly as they were signed. Nothing reads the body before this."""
    notice, moment = request.headers.get("webhook-id", ""), request.headers.get("webhook-timestamp", "")
    body = await request.body()
    # The sender may put more than one signature here, while a key takes the place of another.
    sent = request.headers.get("webhook-signature", "").split()[:5]
    expected = [sign(key, notice, moment, body) for key in keys(CARRIER_KEYS)]
    if not any([is_one_of(signature, expected) for signature in sent]):
        raise HTTPException(401, "Wrong signature")
    # From here on, the carrier wrote these texts.
    if not notice or len(notice) > LONGEST_ID or not moment.isdecimal() or len(moment) > 12 \
            or abs(clock.now() - int(moment)) > TOLERANCE:
        raise HTTPException(401, "Old or incomplete notice")
    return notice, body


def is_new(db: sqlite3.Connection, notice: str) -> bool:
    """Write the identifier down. It is saved together with the change, or neither of them is."""
    done = db.execute("INSERT INTO notices (id, at) VALUES (?, ?) ON CONFLICT DO NOTHING", (notice, clock.now()))
    return done.rowcount == 1
```

En `app/partners.py`, importa `Depends` de `fastapi`, `ValidationError` de `pydantic`, e `is_new` y `signed_notice` de `app.signatures`. Reemplaza `delivery`:

```python
@router.post("/webhooks/deliveries")
def delivery(db: Database, signed: Annotated[tuple[str, bytes], Depends(signed_notice)]) -> dict[str, str]:
    """The carrier calls this address when a delivery changes."""
    identifier, body = signed
    try:
        notice = Delivery.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422, "The notice needs an order and a status") from None
    if not is_new(db, identifier):
        # The carrier did not receive our first answer. The work is done, so it can stop trying.
        return {"status": "already received"}
    record_delivery(db, notice.order, notice.status)
    return {"status": "received"}
```

En `app/database.py`, agrega esto debajo de `DOCUMENTS`, cambia `FORMAT` a 7 y usa `TABLES + DOCUMENTS + NOTICES +` en `prepare`. La segunda parte va en `upgrade`, después de la etapa de la versión 5:

```python
NOTICES = "CREATE TABLE notices (id TEXT PRIMARY KEY, at INTEGER NOT NULL);"
```

```python
        if version == 6:
            connection.execute(NOTICES)
            version = 7
```

En `app/retention.py`, importa `signatures` de `app` y agrega esto al final de `delete_old`:

```python
    # An older notice is refused by its time, so its identifier has no more use.
    db.execute("DELETE FROM notices WHERE at < ?", (now - 2 * signatures.TOLERANCE,))
```

En `app/main.py`, importa `CARRIER_KEYS` y llama a `keys(CARRIER_KEYS)` debajo de `keys(FEED_KEYS)`. Ahora las pruebas más viejas. Fallan porque se escribieron cuando cualquiera podía ser el transportista:

- En la tabla de `tests/test_access.py`, la fila de `/webhooks/deliveries` pasa a ser `{VISITOR: {401}, SUPPLIER: {401}, STAFF: {401}}`. Ninguna persona es el transportista.
- En `tests/test_portal.py`, `test_the_carrier_changes_the_status`. En `tests/test_security.py`, `test_a_sent_order_does_not_change_its_price` y `test_the_notice_of_the_carrier_has_a_possible_number`. En cada una, agrega el parámetro `carrier_notice` y reemplaza `json=NOTICE` por `**carrier_notice(NOTICE)`, donde `NOTICE` es el diccionario que ya está ahí.
- `test_a_delivery_never_goes_back`, que está en `tests/test_access.py` y quizá también en `tests/test_security.py`, envía muchos avisos, así que cada uno necesita su propio identificador. Agrega `import secrets` al archivo y usa el comienzo de abajo.
- Las dos pruebas que arman datos de una etapa anterior necesitan `db.execute("DROP TABLE notices")` debajo de la línea de `DROP TABLE documents`.

```python
def test_a_delivery_never_goes_back(visitor, log_in, carrier_notice):
    def notice(order, status):
        new = carrier_notice({"order": order, "status": status}, secrets.token_hex(8))
        return visitor.post("/webhooks/deliveries", **new).status_code
```

Ejecuta las pruebas y `check.py notice-without-a-signature`. Después sé el transportista. Crea una clave de práctica y pon el mismo valor, en el lugar de `KEY`, en dos terminales. En Bash:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
export STOCKGATE_CARRIER_KEYS=KEY
```

En PowerShell, la segunda línea es otra:

```powershell
$env:STOCKGATE_CARRIER_KEYS = "KEY"
```

Inicia el portal en una terminal, y en la otra envía estos avisos:

```bash
cd ../application-security-study-guide/practice/m07/signed-webhooks
python send_notice.py 1 sent --id notice-7
python send_notice.py 1 sent --id notice-7
python send_notice.py 1 delivered --minutes-ago 10
python send_notice.py 1 delivered --change
python send_notice.py 2 sent
```

## Resultados esperados

Con el pedido 1 aprobado y el pedido 2 abierto, como en los datos del portal:

```text
notice-7 200 {"status":"received"}
notice-7 200 {"status":"already received"}
notice-1941d196 401 {"detail":"Old or incomplete notice"}
notice-4fde22a1 401 {"detail":"Wrong signature"}
notice-c8e69813 409 {"detail":"This order cannot have this status now"}
```

Los otros identificadores son aleatorios. El último aviso tiene una firma perfecta, y el portal igual dice que no: nadie aprobó el pedido 2. El verificador muestra `0 problem(s)`.

## Errores comunes

Leer el JSON y escribirlo de nuevo antes del HMAC: un espacio cambia, y un aviso bueno se rechaza. Comprobar la firma solo cuando existe: quien no envía ninguna entra. Confiar en el encabezado `User-Agent` del transportista: cualquiera lo escribe. Un identificador nuevo en cada nuevo intento del mismo aviso: el portal hace el trabajo dos veces. "Old or incomplete notice" en todos los avisos: compara los relojes de los dos equipos.

## Seguridad

La clave de la práctica queda en el historial de tu terminal, así que úsala solo aquí. El programa `send_notice.py` llama solo a `127.0.0.1`. Una biblioteca real de Standard Webhooks espera una clave que empieza con `whsec_`, seguida de bytes aleatorios en base64, y usa esos bytes. Nuestro portal usa el texto de la clave directamente. Para hablar con una biblioteca así, el portal tendría que decodificar primero la clave de esa forma.

## Actividad guiada

1. En `delivery`, guarda el resultado de `is_new` y llama a `db.commit()` justo después. ¿Qué prueba falla, y qué vería el transportista en la vida real? Deshazlo.
2. La hora puede diferir en cinco minutos, pero los identificadores se guardan por diez. Imagina un transportista con el reloj cuatro minutos adelantado, y escribe la prueba que falla cuando `delete_old` usa solo `signatures.TOLERANCE`. El reloj `moving` es de M03.
3. El sistema del transportista fue invadido, y el atacante tiene la clave. ¿Qué puede hacer en Stockgate, qué no puede, y qué hace Nortefrio primero?

Compara con la [respuesta](../answers/README.es.md#webhooks-firmados).

## Resumen

Calcula el HMAC sobre el cuerpo en bruto, con el identificador y la hora. Rechaza lo que es viejo, y haz cada aviso una vez, en la misma transacción que su cambio. Después aplica las reglas del negocio, porque un remitente verdadero todavía puede equivocarse.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Un cliente externo seguro](../a-safe-outgoing-client/README.es.md) · [Siguiente: Límites para el trabajo costoso](../limits-on-expensive-work/README.es.md)
