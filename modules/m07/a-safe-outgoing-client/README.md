# A Safe Outgoing Client

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Allow only known partners, check the address in use and limit time, size and redirects

## Prerequisites

[Addresses from Visitors](../addresses-from-visitors/README.md). Work in `my-stockgate`.

## Concepts

Nortefrio works with two or three carriers, and it knows their addresses. So the portal does not need to recognize every bad address of the world. It needs a short list of good ones, in a setting that the visitor does not control. Everything else is refused, without a call.

The list compares the **origin**: scheme, host and port, always written in the same way. Comparing the beginning of the text is not enough, because `https://tracking.example.attacker.example/` begins like the good one.

A known carrier can also have a bad day, or be invaded. So the client has five more rules:

- **No redirect.** `http.client` never follows one. A 302 is only an answer that we do not show.
- **The number that was checked is the number called.** The name is asked once. If any number behind it is internal, nobody is called.
- **One time for the whole answer.** The timeout of a socket starts again with each byte, so a server that sends one byte per second never reaches it. A separate clock ends the call.
- **A limit of size.** We read one byte more than the limit, only to know that it passed.
- **Text, not page.** The template escapes the answer, as in M05.

What do we lose? A new carrier needs a change of setting, and a carrier that moves its page stops working until someone looks. It is a small price for knowing where the server goes.

## Examples

The proof, in `tests/test_security.py`. The fixture is a small carrier that writes down who visited it:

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

Add this to `app/settings.py`, with the two imports at the top:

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

The client is ready in stage 0.6. Copy it and read it, function by function:

```bash
cp ../application-security-study-guide/stockgate/0.6/app/outgoing.py app/
```

This is the part that closes the trick of the changing name. It returns a number, and `connect` calls that number, while the certificate is still checked against the name:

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

In `app/partners.py`, delete `import urllib.request`, add `from app.outgoing import Refused, read_page`, and replace `tracking`:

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

In `app/main.py`, import `carriers` from `app.settings` too, and call `carriers()` below `keys(FEED_KEYS)`: a wrong address stops the start. The older `test_tracking`, in `tests/test_portal.py`, now has to say that its carrier is known. Add the parameter `monkeypatch` to it, and this first line:

```python
    monkeypatch.setenv("STOCKGATE_CARRIERS", carrier)
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py address-inside-the-network
```

To use it, start again the small server of the last lesson, which now plays the carrier. In Bash:

```bash
export STOCKGATE_CARRIERS=http://127.0.0.1:9000
python -m app
```

In PowerShell:

```powershell
$env:STOCKGATE_CARRIERS = "http://127.0.0.1:9000"
python -m app
```

## Expected results

Before the fix, the tests cannot even start, because `app.outgoing` does not exist. After it, all pass, and the checker finds no problem. In the portal, `http://127.0.0.1:9000/note.txt` still works, because this time you allowed it. The other two addresses of the last lesson, and the one with `file://`, receive:

```text
{"detail":"This is not the address of a known carrier"}
```

The commands were run in Bash. The ones of PowerShell were not run here.

## Common errors

`address in carriers` with the whole text: a page of the carrier has a path, so it never matches, and someone changes it to `startswith`. Turning the redirects on "because the carrier moved": put the new address in the setting. Checking the name and giving the name to the client: it asks again. Showing the error of the network to the visitor: it describes what is inside.

## Safety

`http` without encryption is accepted only for this machine, for the practice. A real carrier needs `https`, and the portal refuses to start without it. In a real network, add a second layer: a firewall that lets this server reach only the addresses that it needs.

## Guided activity

1. Write a test for the clock: a carrier that sends one byte every 0.05 seconds, 100 times. Make `outgoing.SECONDS` small. Then find in `read_page` the line that makes the test pass, and take it out for a moment.
2. A colleague proposes `https://*.carrier.example` in the setting, "so that we never have to change it". What has to be true for this to be safe?
3. `address_to_call` accepts `127.0.0.1` when the setting has this number, and refuses a name that leads to `127.0.0.1`. Why are the two cases different?

Compare with the [answer](../answers/README.md#a-safe-outgoing-client).

## Summary

List the few places that your server needs, and compare the exact origin. Call the number that you checked, follow no redirect, and limit the time of the whole answer and its size. The visitor may choose a page of a partner, and never the partner.

## Navigation

[Guide](../../../README.md) · [Previous: Addresses from Visitors](../addresses-from-visitors/README.md) · [Next: Signed Webhooks](../signed-webhooks/README.md)
