# Un cliente externo seguro

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Permitir solo socios conocidos, comprobar la dirección usada y limitar tiempo, tamaño y redirecciones

## Prerrequisitos

[Direcciones que vienen de visitantes](../addresses-from-visitors/README.es.md). Trabaja en `my-stockgate`.

## Conceptos

Nortefrio trabaja con dos o tres transportistas, y conoce sus direcciones. Entonces el portal no necesita reconocer toda dirección mala del mundo. Necesita una lista corta de buenas, en una configuración que el visitante no controla. Todo lo demás se rechaza, sin ninguna llamada.

La lista compara el **origen**: esquema, host y puerto, siempre escritos de la misma forma. Comparar el comienzo del texto no basta, porque `https://tracking.example.attacker.example/` empieza como la dirección buena.

Un transportista conocido también puede tener un mal día, o ser invadido. Por eso el cliente tiene cinco reglas más:

- **Sin redirección.** `http.client` nunca sigue una. Un 302 es solo una respuesta que no mostramos.
- **El número comprobado es el número llamado.** El nombre se pregunta una vez. Si algún número detrás de él es interno, no se llama a nadie.
- **Un tiempo para la respuesta entera.** El timeout de un socket empieza de nuevo con cada byte, así que un servidor que envía un byte por segundo nunca lo alcanza. Un reloj separado termina la llamada.
- **Un límite de tamaño.** Leemos un byte más que el límite, solo para saber que se pasó.
- **Texto, no página.** La plantilla escapa la respuesta, como en M05.

¿Qué perdemos? Un transportista nuevo necesita un cambio de configuración, y uno que muda su página de lugar deja de funcionar hasta que alguien mire. Es un precio pequeño por saber adónde va el servidor.

## Ejemplos

La demostración, en `tests/test_security.py`. La fixture es un pequeño transportista que anota quién lo visitó:

```python
import http.server
import socket
import threading

from app import outgoing


class CarrierPage(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.seen.append(self.path)
        self.send_response(302 if self.path == "/moved" else 200)
        self.send_header("Location", "/secret")
        self.end_headers()
        self.wfile.write(b"a" * 20_001 if self.path == "/large" else b"The truck left on Monday")

    def log_message(self, *arguments):
        pass


@pytest.fixture
def carrier(monkeypatch):
    with http.server.HTTPServer(("127.0.0.1", 0), CarrierPage) as server:
        server.seen = []
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        monkeypatch.setenv("STOCKGATE_CARRIERS", f"http://127.0.0.1:{server.server_port}")
        yield server
        server.shutdown()
        thread.join()


def track(person, address):
    return person.post("/orders/1/tracking", data={"address": address})


def test_only_a_known_carrier_is_called(carrier, log_in):
    ana, port = log_in("ana"), carrier.server_port
    assert "The truck left on Monday" in track(ana, f"http://127.0.0.1:{port}/orders/1").text
    for host in (f"localhost:{port}", f"2130706433:{port}", f"127.0.0.1:{port}@other.example", "127.0.0.1"):
        assert track(ana, f"http://{host}/").status_code == 400
    assert carrier.seen == ["/orders/1"]


def test_a_redirect_and_a_large_answer_are_refused(carrier, log_in):
    ana, start = log_in("ana"), f"http://127.0.0.1:{carrier.server_port}"
    assert [track(ana, start + path).status_code for path in ("/moved", "/large")] == [400, 400]
    assert carrier.seen == ["/moved", "/large"]


@pytest.mark.parametrize("number", ["127.0.0.1", "10.0.0.8", "169.254.169.254", "::1"])
def test_a_name_that_leads_inside_is_refused(monkeypatch, number):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *_, **__: [
        (socket.AF_INET, socket.SOCK_STREAM, 0, "", (each, 443)) for each in ("93.184.215.14", number)])
    with pytest.raises(outgoing.Refused):
        outgoing.address_to_call("tracking.example", 443)
```

Agrega esto a `app/settings.py`, con los dos imports al inicio:

```python
from ipaddress import ip_address
from urllib.parse import urlsplit

CARRIERS = "STOCKGATE_CARRIERS"


def as_origin(address: str) -> str:
    """The scheme, the host and the port, always written in the same way: https://tracking.example:443"""
    parts = urlsplit(address)
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username is not None:
        raise ValueError("Not an address of the web")
    host = f"[{parts.hostname}]" if ":" in parts.hostname else parts.hostname
    return f"{parts.scheme}://{host}:{parts.port or {'http': 80, 'https': 443}[parts.scheme]}"


def carriers() -> set[str]:
    """The only places that the portal calls, separated by commas. Without this setting, it calls nobody."""
    found = {as_origin(text.strip()) for text in os.environ.get(CARRIERS, "").split(",") if text.strip()}
    for origin in found:
        if origin.startswith("http://") and not is_this_machine(urlsplit(origin).hostname or ""):
            raise RuntimeError(f"Each address of {CARRIERS} needs https. Only 127.0.0.1 may use http, for the practice")
    return found


def is_this_machine(host: str) -> bool:
    try:
        return ip_address(host).is_loopback
    except ValueError:
        return False
```

El cliente está listo en la etapa 0.6. Cópialo y léelo, función por función:

```bash
cp ../application-security-study-guide/stockgate/0.6/app/outgoing.py app/
```

Esta es la parte que cierra el truco del nombre que cambia. Devuelve un número, y `connect` llama a ese número, mientras el certificado se sigue comprobando con el nombre:

```python
def address_to_call(host: str, port: int) -> str:
    """Return the number that will really be called.

    Who wrote a number in the settings chose that machine. A name is different: its owner decides where it
    leads and may change it, so every number behind it must be of the public internet.
    """
    try:
        return str(ip_address(host))
    except ValueError:
        pass
    found = [str(entry[4][0]) for entry in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
    if not found or not all(ip_address(number).is_global for number in found):
        raise Refused("The carrier has an address that the portal does not call")
    return found[0]
```

En `app/partners.py`, borra `import urllib.request`, agrega `from app.outgoing import Refused, read_page` y reemplaza `tracking`:

```python
@router.post("/orders/{order_id}/tracking", response_class=HTMLResponse)
def tracking(request: Request, db: Database, mine: MyOrders, person: Person, order_id: OrderId,
             address: Annotated[str, Form(max_length=2000)]) -> Response:
    """Show the tracking page of the carrier inside the portal, as text."""
    order = mine.find(order_id)
    try:
        text = read_page(address)
    except Refused as refusal:
        raise HTTPException(400, str(refusal)) from None
    return pages.TemplateResponse(request, "tracking.html", {"person": person, "order": order, "text": text})
```

En `app/main.py`, importa también `carriers` de `app.settings` y llama a `carriers()` debajo de `keys(FEED_KEYS)`: una dirección equivocada impide el inicio. La vieja `test_tracking`, en `tests/test_portal.py`, ahora tiene que decir que su transportista es conocido. Agrégale el parámetro `monkeypatch` y esta primera línea:

```python
    monkeypatch.setenv("STOCKGATE_CARRIERS", carrier)
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py address-inside-the-network
```

Para usarlo, inicia de nuevo el pequeño servidor de la lección anterior, que ahora hace el papel del transportista. En Bash:

```bash
export STOCKGATE_CARRIERS=http://127.0.0.1:9000
python -m app
```

En PowerShell:

```powershell
$env:STOCKGATE_CARRIERS = "http://127.0.0.1:9000"
python -m app
```

## Resultados esperados

Antes de la corrección, las pruebas ni empiezan, porque `app.outgoing` no existe. Después de ella, todas pasan, y el verificador no encuentra problemas. En el portal, `http://127.0.0.1:9000/note.txt` todavía funciona, porque esta vez tú lo permitiste. Las otras dos direcciones de la lección anterior, y la que tiene `file://`, reciben:

```text
{"detail":"This is not the address of a known carrier"}
```

Los comandos se ejecutaron en Bash. Los de PowerShell no se ejecutaron aquí.

## Errores comunes

`address in carriers` con el texto entero: una página del transportista tiene una ruta, así que nunca es igual, y alguien lo cambia por `startswith`. Activar las redirecciones "porque el transportista se mudó": pon la dirección nueva en la configuración. Comprobar el nombre y darle el nombre al cliente: pregunta de nuevo. Mostrar el error de la red al visitante: describe lo que hay dentro.

## Seguridad

`http` sin cifrado se acepta solo para este equipo, para la práctica. Un transportista real necesita `https`, y el portal se niega a iniciar sin él. En una red real, agrega una segunda capa: un firewall que deja a este servidor llegar solo a las direcciones que necesita.

## Actividad guiada

1. Escribe una prueba para el reloj: un transportista que envía un byte cada 0.05 segundos, 100 veces. Haz pequeño `outgoing.SECONDS`. Después encuentra en `read_page` la línea que hace pasar la prueba, y quítala por un momento.
2. Un colega propone `https://*.carrier.example` en la configuración, "para no tener que cambiarla nunca". ¿Qué tiene que ser verdad para que esto sea seguro?
3. `address_to_call` acepta `127.0.0.1` cuando la configuración tiene ese número, y rechaza un nombre que lleva a `127.0.0.1`. ¿Por qué son distintos los dos casos?

Compara con la [respuesta](../answers/README.es.md#un-cliente-externo-seguro).

## Resumen

Lista los pocos lugares que tu servidor necesita, y compara el origen exacto. Llama al número que comprobaste, no sigas redirecciones, y limita el tiempo de la respuesta entera y su tamaño. El visitante puede elegir una página de un socio, nunca el socio.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Direcciones que vienen de visitantes](../addresses-from-visitors/README.es.md) · [Siguiente: Webhooks firmados](../signed-webhooks/README.es.md)
