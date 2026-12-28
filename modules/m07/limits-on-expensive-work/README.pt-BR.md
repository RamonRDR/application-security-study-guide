# Limites para o trabalho caro

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar a requisição que mais custa e limitá-la antes que ela pare o serviço

## Pré-requisitos

[Webhooks assinados](../signed-webhooks/README.pt-BR.md).

## Conceitos

Um atacante nem sempre quer os seus dados. Às vezes basta que ninguém consiga trabalhar. E nem é preciso um atacante: uma transportadora lenta em uma segunda-feira cheia faz o mesmo. A pergunta é o que uma requisição barata faz o servidor fazer.

No portal, três requisições custam muito mais que as outras:

| Requisição | O que gasta | Limite |
|---|---|---|
| Um login, também um errado | Processador e 16 MB, por escolha nossa no M06 | 4 ao mesmo tempo |
| Uma página de rastreamento | Uma thread que espera por até alguns segundos | 4 ao mesmo tempo |
| Um corpo enorme | O disco, antes de o nosso código ver o arquivo | Cerca de 5 MB |

As funções do portal dividem [40 threads](https://www.starlette.dev/threadpool/). Quando 40 pessoas esperam a mesma transportadora lenta, a página de pedidos fica sem thread. Então cada trabalho caro recebe poucos lugares. Quem não encontra nenhum espera um pouco e depois recebe [503 com `Retry-After`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/503): "agora não". É melhor recusar alguns do que parar para todos.

Há mais uma coisa que uma requisição pode segurar: o banco. O SQLite aceita um escritor por vez, e cada visita escreve a hora da sessão. Enquanto `tracking` espera a transportadora com essa mudança aberta, ninguém mais consegue escrever. Então ele salva primeiro e chama depois.

## Exemplos

Primeiro meça. Com o portal em execução, em outro terminal:

```bash
python ../application-security-study-guide/practice/m07/limits-on-expensive-work/measure.py
```

Ele faz uma requisição de cada tipo, cinco vezes, e depois 60 logins errados juntos, com nomes que não existem. Anote os números. A prova, em `tests/test_security.py`:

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

Acrescente isto a `app/limits.py`, com os imports no início:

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

Em `app/access.py`, importe `PASSWORDS` de `app.limits`. Em `login`, a linha de `check_password` passa a ser a primeira parte. Em `reset`, a linha de `UPDATE people` passa a ser a segunda:

```python
    with PASSWORDS.one():
        right = check_password(password, person["password"] if person else None)
```

```python
    with PASSWORDS.one():
        new = hash_password(password)
    db.execute("UPDATE people SET password = ? WHERE id = ?", (new, person["id"]))
```

Em `app/partners.py`, importe `OUTGOING` de `app.limits`. Em `tracking`, as linhas `try:` e `text = read_page(address)` passam a ser:

```python
    # Give the database back before the call. While this request holds it, nobody else can write.
    db.commit()
    try:
        with OUTGOING.one():
            text = read_page(address)
```

Em `app/main.py`, importe `LimitBody` de `app.limits` e ponha isto abaixo de `carriers()`:

```python
    app.add_middleware(LimitBody)
```

Execute os testes, inicie o portal de novo e meça mais uma vez.

## Resultados esperados

Antes, na nossa máquina Linux com 4 processadores:

```text
GET /health        1.6 ms
GET /orders        2.3 ms
GET /orders/1      2.3 ms
POST /login      163.3 ms
60 logins together: {401: 60}, in 3.0 s
ana waited 1.7 s for her orders
```

E depois:

```text
GET /health        1.4 ms
GET /orders        1.9 ms
GET /orders/1      2.2 ms
POST /login      149.0 ms
60 logins together: {401: 60}, in 2.6 s
ana waited 0.9 s for her orders
```

Um login custa cerca de 70 vezes uma página de pedidos. Os logins não ficaram mais rápidos: os processadores fazem o mesmo trabalho. O que mudou foi a Ana. Em três execuções, ela esperou de 1.2 a 1.7 segundo antes e de 0.8 a 0.9 depois. Ela ainda espera, porque os logins que estão na fila também seguram threads. Os seus números serão diferentes. Os três testes falhavam antes da mudança, um deles com esta mensagem:

```text
sqlite3.OperationalError: database is locked
```

## Erros comuns

Deixar o hash da senha mais rápido para ganhar tempo: o atacante do M06 também ganha. Pôr o limite só no tamanho do documento, depois que o formulário foi lido: o disco já recebeu tudo. Esquecer de devolver o lugar depois de um erro: depois de quatro erros, ninguém entra, e por isso `one` usa `finally`. Esperar um lugar sem fim: a fila de pessoas vira o novo problema.

## Segurança

O programa envia 60 requisições, só para `127.0.0.1`. Não meça um sistema que não é seu e não meça um real da sua equipe sem avisar quem cuida dele. Para o serviço, um teste de carga e um ataque parecem iguais.

## Atividade guiada

1. Preveja o que `measure.py` mostra com `PASSWORDS = Turns(places=1, seconds=5)`, usando o tempo de um login. Experimente e ponha o 4 de volta.
2. O portal agora roda como 8 processos, atrás de um proxy. Quantos logins são calculados ao mesmo tempo? Para cada limite (lugares, tamanho do corpo, tentativas de senha), diga se ele deve morar no portal, no proxy ou nos dois.
3. Apague `db.commit()` de `tracking` e execute os testes. Depois descreva o que o Bruno vê no portal real enquanto a transportadora da Ana está lenta.

Compare com a [resposta](../answers/README.pt-BR.md#limites-para-o-trabalho-caro).

## Resumo

Meça qual requisição mais faz o servidor trabalhar. Dê a ela poucos lugares, uma espera curta e uma recusa clara. Limite o corpo antes que ele seja guardado e não segure nada de que os outros precisam enquanto espera alguém de fora.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Webhooks assinados](../signed-webhooks/README.pt-BR.md) · [Próxima: Falhar com segurança](../failing-safely/README.pt-BR.md)
