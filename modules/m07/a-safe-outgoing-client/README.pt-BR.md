# Um cliente externo seguro

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Permitir só parceiros conhecidos, conferir o endereço usado e limitar tempo, tamanho e redirecionamentos

## Pré-requisitos

[Endereços vindos de visitantes](../addresses-from-visitors/README.pt-BR.md). Trabalhe em `my-stockgate`.

## Conceitos

A Nortefrio trabalha com duas ou três transportadoras e sabe os endereços delas. Então o portal não precisa reconhecer todo endereço ruim do mundo. Ele precisa de uma lista curta de bons, em uma configuração que o visitante não controla. Todo o resto é recusado, sem nenhuma chamada.

A lista compara a **origem**: esquema, host e porta, sempre escritos da mesma forma. Comparar o começo do texto não basta, porque `https://tracking.example.attacker.example/` começa como o endereço bom.

Uma transportadora conhecida também pode ter um dia ruim, ou ser invadida. Então o cliente tem mais cinco regras:

- **Sem redirecionamento.** O `http.client` nunca segue um. Um 302 é só uma resposta que não mostramos.
- **O número conferido é o número chamado.** O nome é perguntado uma vez. Se algum número por trás dele é interno, ninguém é chamado.
- **Um tempo para a resposta inteira.** O timeout de um socket recomeça a cada byte, então um servidor que envia um byte por segundo nunca o alcança. Um relógio separado encerra a chamada.
- **Um limite de tamanho.** Lemos um byte além do limite, só para saber que passou.
- **Texto, não página.** O template escapa a resposta, como no M05.

O que perdemos? Uma transportadora nova precisa de uma mudança na configuração, e uma que muda a página de lugar para de funcionar até alguém olhar. É um preço pequeno para saber aonde o servidor vai.

## Exemplos

A prova, em `tests/test_security.py`. A fixture é uma pequena transportadora que anota quem a visitou:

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

Acrescente isto a `app/settings.py`, com os dois imports no início:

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

O cliente está pronto na etapa 0.6. Copie e leia, função por função:

```bash
cp ../application-security-study-guide/stockgate/0.6/app/outgoing.py app/
```

Esta é a parte que fecha o truque do nome que muda. Ela devolve um número, e `connect` chama esse número, enquanto o certificado ainda é conferido com o nome:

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

Em `app/partners.py`, apague `import urllib.request`, acrescente `from app.outgoing import Refused, read_page` e substitua `tracking`:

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

Em `app/main.py`, importe também `carriers` de `app.settings` e chame `carriers()` abaixo de `keys(FEED_KEYS)`: um endereço errado impede o início. O antigo `test_tracking`, em `tests/test_portal.py`, agora precisa dizer que a transportadora dele é conhecida. Acrescente a ele o parâmetro `monkeypatch` e esta primeira linha:

```python
    monkeypatch.setenv("STOCKGATE_CARRIERS", carrier)
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py address-inside-the-network
```

Para usar, inicie de novo o pequeno servidor da aula anterior, que agora faz o papel da transportadora. No Bash:

```bash
export STOCKGATE_CARRIERS=http://127.0.0.1:9000
python -m app
```

No PowerShell:

```powershell
$env:STOCKGATE_CARRIERS = "http://127.0.0.1:9000"
python -m app
```

## Resultados esperados

Antes da correção, os testes nem começam, porque `app.outgoing` não existe. Depois dela, todos passam, e o verificador não encontra problema. No portal, `http://127.0.0.1:9000/note.txt` ainda funciona, porque desta vez você permitiu. Os outros dois endereços da aula anterior, e o que tem `file://`, recebem:

```text
{"detail":"This is not the address of a known carrier"}
```

Os comandos foram executados no Bash. Os do PowerShell não foram executados aqui.

## Erros comuns

`address in carriers` com o texto inteiro: uma página da transportadora tem um caminho, então nunca é igual, e alguém troca por `startswith`. Ligar os redirecionamentos "porque a transportadora mudou": ponha o endereço novo na configuração. Conferir o nome e entregar o nome ao cliente: ele pergunta de novo. Mostrar o erro da rede ao visitante: ele descreve o que há dentro.

## Segurança

`http` sem cifra é aceito só para esta máquina, para a prática. Uma transportadora real precisa de `https`, e o portal se recusa a iniciar sem ele. Em uma rede real, acrescente uma segunda camada: um firewall que deixa este servidor alcançar só os endereços de que precisa.

## Atividade guiada

1. Escreva um teste para o relógio: uma transportadora que envia um byte a cada 0.05 segundo, 100 vezes. Deixe `outgoing.SECONDS` pequeno. Depois encontre em `read_page` a linha que faz o teste passar e tire-a por um momento.
2. Um colega propõe `https://*.carrier.example` na configuração, "para nunca precisarmos mudar". O que precisa ser verdade para isso ser seguro?
3. `address_to_call` aceita `127.0.0.1` quando a configuração tem esse número e recusa um nome que leva a `127.0.0.1`. Por que os dois casos são diferentes?

Compare com a [resposta](../answers/README.pt-BR.md#um-cliente-externo-seguro).

## Resumo

Liste os poucos lugares de que o seu servidor precisa e compare a origem exata. Chame o número que você conferiu, não siga redirecionamentos e limite o tempo da resposta inteira e o tamanho dela. O visitante pode escolher uma página de um parceiro, nunca o parceiro.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Endereços vindos de visitantes](../addresses-from-visitors/README.pt-BR.md) · [Próxima: Webhooks assinados](../signed-webhooks/README.pt-BR.md)
